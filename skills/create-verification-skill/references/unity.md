# Unity games

Read this when the surface is a Unity game. It answers the interview in section 1 for Unity and shapes the Launch, Doctor, Drive, Evidence and Cleanup sections of the generated skill. Every command below was run on Windows against a Unity 6 project, except the macOS path and the player and web build rows. The generated skill still proves its own copy in section 4.

## Find the editor

Read the version from `ProjectSettings/ProjectVersion.txt` (`m_EditorVersion: 6000.4.12f1`). Unity Hub installs it at:

- Windows: `C:/Program Files/Unity/Hub/Editor/<version>/Editor/Unity.exe`
- macOS: `/Applications/Unity/Hub/Editor/<version>/Unity.app/Contents/MacOS/Unity`

If that version is not installed, report it and stop. Opening the project with another version upgrades and reimports it.

## Isolate

One project folder can be open in one editor at a time. While an editor has it open, `Temp/UnityLockfile` exists and a second batch run fails at once with exit code 1:

```text
Aborting batchmode due to fatal error:
It looks like another Unity instance is running with this project open.
```

The human may have the editor open on their checkout, so never drive it. Drive a separate git worktree of the project instead:

```sh
git -C <project> worktree add --detach <worktree> <ref>
```

A new worktree has no `Library/`, so the first editor run imports every asset (3m45s for a small Unity 6 URP project the first time on a machine, about 2 minutes for the next fresh worktree; large projects take far longer). The import happens inside whatever run comes first, so give that run a long timeout and report the time. Later runs in the same worktree reuse `Library/`.

Keep the evidence folder outside the worktree: `git worktree remove` deletes everything inside it. A local server the game talks to has its own fixed port; check the port is free before launching it.

Editor PlayerPrefs are per OS user, keyed by `companyName` and `productName` from `ProjectSettings/ProjectSettings.asset`, not per folder. The worktree run reads and writes the same PlayerPrefs as the human's editor (Windows: registry `HKCU\Software\Unity\UnityEditor\<company>\<product>`). If the game keeps a login, player id or save there, export the key before the run and import it in cleanup:

```powershell
reg export "HKCU\Software\Unity\UnityEditor\<company>\<product>" "<evidence>/playerprefs-before.reg" /y
# cleanup: import only merges, so delete the key first or values the run added stay
reg delete "HKCU\Software\Unity\UnityEditor\<company>\<product>" /f
reg import "<evidence>/playerprefs-before.reg"
```

If the export failed because the key did not exist, cleanup only deletes it.

## Launch and drive

`-nographics` removes the graphics device; leave it off whenever you need pixels. Pick the path by what the journey needs:

| Path | Use it when | Command shape |
| --- | --- | --- |
| Editor entry point | The project already has a static method that does the journey and calls `EditorApplication.Exit(code)` (a smoke test, a snapshot tool). Its exit code is the run's. It runs in edit mode, so it cannot play a scene. | `Unity.exe -batchmode -projectPath <wt> -executeMethod <Ns.Class.Method> -logFile <evidence>/run.log` |
| Play Mode test | The journey needs the real scene running: `Update`, coroutines, input, network messages per frame. Needs `com.unity.test-framework` in `Packages/manifest.json`. | `Unity.exe -batchmode -projectPath <wt> -runTests -testPlatform PlayMode -testFilter <Class.Method> -testResults <evidence>/results.xml -logFile <evidence>/run.log` |
| Player build | The change only shows in a built player (platform defines, stripping, build settings). Build with the project's own build method, then run the player with `-logFile`. | project-specific |
| Web build | The game ships to the browser. Serve the build and drive it with the web recipe in section 1 (browser/CDP). | project-specific |

Do not pass `-quit` with `-runTests`: the test runner exits on its own, 0 when every test passed and 2 when one failed. Put `[UnityTest, Timeout(<ms>)]` on the drive test so a wait that never ends fails the run instead of hanging it. Start the editor with `Start-Process -PassThru` to record its id, then `WaitForExit(<ms>)` and read `ExitCode`.

When the project has no test for the journey, the generated skill ships one as verification scaffolding: a folder it copies into the worktree's `Assets/` before the run and deletes in cleanup. The shape that ran:

```json
{
    "name": "VerifyDrive",
    "references": ["UnityEngine.TestRunner", "UnityEditor.TestRunner", "UnityEngine.UI", "Unity.InputSystem"],
    "overrideReferences": true,
    "precompiledReferences": ["nunit.framework.dll"],
    "autoReferenced": false,
    "defineConstraints": ["UNITY_INCLUDE_TESTS"]
}
```

The test loads the game's scene with `EditorSceneManager.LoadSceneAsyncInPlayMode(path, new LoadSceneParameters())`, so the scene does not need to be in the build list. It reads paths from environment variables (`VERIFY_EVIDENCE`), not from the project.

Drive the way a player does. Find a control by what the player sees (a button's label text, a named screen), then press it with an Input System pointer at the control's screen position, so the click goes through the EventSystem raycast and the button's interactable state. Never call `button.onClick.Invoke()`, model setters or message handlers: they skip what the player goes through.

Batch mode has no focused window, and by default the Input System disables pointer devices without focus and drops their events. Set both before queueing input:

```csharp
InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
Mouse mouse = InputSystem.AddDevice<Mouse>("VerifyMouse");
Vector2 point = RectTransformUtility.WorldToScreenPoint(null, rect.TransformPoint(rect.rect.center)); // overlay canvas: null camera
InputSystem.QueueStateEvent(mouse, new MouseState { position = point });                                // move, then yield 2 frames
InputSystem.QueueStateEvent(mouse, new MouseState { position = point }.WithButton(MouseButton.Left));  // press, yield 2 frames
InputSystem.QueueStateEvent(mouse, new MouseState { position = point });                                // release, yield 2 frames
```

The batch-mode screen is 640x480; compute positions from the live layout, never hard-code them.

## Evidence

- Screen PNG: batch mode never reaches end of frame, so `yield return new WaitForEndOfFrame()` (and `ScreenCapture`, which needs it) hangs. Render the main camera into a `RenderTexture` instead (`camera.targetTexture`, `camera.Render()`, `ReadPixels`, `EncodeToPNG`). A camera does not draw Screen Space Overlay canvases, so for the capture only, switch each root overlay canvas to `ScreenSpaceCamera` with that camera, wait one frame for layout, capture, then switch back. The texture size sets the PNG size, independent of the 640x480 screen.
- Log: `-logFile <evidence>/run.log` with an absolute path. Have the test `Debug.Log` the state before and after the action with a fixed prefix, so the log alone shows what changed.
- Test results: `-testResults <evidence>/results.xml` (NUnit XML, `result="Passed"` per test).
- Side effects: the server's log or response for the action the player took.

## Doctor

Read-only, before every drive:

- The editor for `m_EditorVersion` exists.
- The worktree has no `Temp/UnityLockfile` (an editor already has it open).
- Each port the game needs is free before launch, and answers from the process you started after launch (a health endpoint if the server has one). Check that the listening process id is the one you recorded (`Get-NetTCPConnection -LocalPort <port> -State Listen`). A launcher such as `dotnet run` starts the server as a child, so run the built server directly.
- The scaffolding folder is present in the worktree's `Assets/`.

## Cleanup

Stop only the process ids you recorded at launch (`Start-Process -PassThru` in PowerShell gives the id). Never kill by name: `Unity.exe` may be the human's editor. A batch editor run exits on its own; stop it only if it outlives its timeout. Restore PlayerPrefs (delete the key, then import the saved file), then remove the worktree, which also deletes the scaffolding (`git -C <project> worktree remove --force <worktree>`; `--force` because `Library/` and the scaffolding are untracked). A skill that keeps the worktree for the next run deletes the scaffolding folder and the `.meta` file Unity made beside it instead. The evidence folder stays; list it after cleanup to prove it.
