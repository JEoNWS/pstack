---
name: csharp-unity-best-practices
description: C# and Unity best practices. Use when reading or editing any .cs file.
paths: ["**/*.cs"]
disable-model-invocation: true
---

# C# and Unity best practices

Apply the **type-system-discipline** principle skill first.

| Rule | Summary |
|------|---------|
| Closed variants | Model variants as an abstract record with a private constructor and sealed nested cases. No `bool` flag plus nullable-field bags. |
| Wrapped primitives | Wrap an id or quantity in a `readonly struct` when two arguments share a primitive but mean different things. Create it through `TryParse` at the boundary. |
| Constructive modeling | Build the shape so the illegal value can't be constructed: start tick plus `uint` duration, not start and end. Strengthen a type only where the loose one forces `!`, a cast, or a "can't happen" throw. |
| Records need `IsExternalInit` | Unity's .NET Standard 2.1 profile lacks it, so records and `init` fail with CS0518. Declare it once per assembly. |
| Nullable reference types | Turn them on for every assembly (`-nullable:enable` in `csc.rsp`, next to each `.asmdef` too). `!` only on inspector-assigned fields (`= null!`). |
| Parse at the boundary | JSON, save files, network messages and inspector data parse once into domain types. Serializer DTOs and `Dictionary<string, object>` stop at that parse. |
| Patterns over casts | Switch expression with type and property patterns > `is T x` > `as` plus null check > `(T)x`. A cast is a crash waiting. |
| Exhaustive switches | Switch expressions over enums with no discard arm. Make CS8509 an error and silence CS8524. The compiler can't check a record hierarchy, so its discard arm throws. |
| Rejections are values | An expected failure (blocked move, not enough gold) returns a result carrying an enum reason. Exceptions are for bugs and broken input, never flow control. |
| Engine-free rules | Game rules live in an asmdef with `"noEngineReferences": true`. Code shared with a server stays inside what both compile (C# 9, .NET Standard 2.1). |
| Seeded randomness | Rules draw from an injected generator seeded from match state. No `UnityEngine.Random`, no unseeded `System.Random`, no `Guid.NewGuid()` in rules. |
| Time as ticks | Rules advance one tick per call. They never read `Time.deltaTime`, `Time.time` or `DateTime.Now`; the view turns frames into ticks. |
| No static mutable state | No `static` fields that change. They leak between matches, and between Play Mode runs when domain reload is off. State lives in an object passed in. |
| Numbers in data | Damage, cooldowns and prices live in data files (ScriptableObject, JSON) parsed at the boundary, not literals in rules. |
| Thin MonoBehaviours | A MonoBehaviour reads input, calls rules and draws the result. Inspector fields are `[SerializeField] private`, never `public`. |
| Cache lookups | `GetComponent`, `Find*` and `FindObjectsByType` (`FindObjectsOfType` before 2023.1) run in `Awake` or come from the inspector, never per frame. |
| No per-frame allocation | `Update` avoids `new` on classes, LINQ, closures, boxing and string building. Reuse buffers and use the `NonAlloc` physics queries. |
| Unity null | A destroyed `UnityEngine.Object` equals `null` only through `==`. `?.`, `??`, `is null` and `is not null` skip that check, so use `== null` or `if (obj)`. |
| No threads on Web | Web builds have no threads. No `Thread`, `Task.Run`, `Parallel` or blocking `.Result`/`.Wait()` in code that ships to Web. Spread slow work across frames. |
| Real tests | Engine-free rules run under `dotnet test` with NUnit. Only code that needs the engine goes to Unity Test Framework, Edit Mode first, Play Mode when it needs frames or physics. |
| Structured logs | Rules return results; the view logs them with an event name and ids (match, player, tick). No bare `Debug.Log("here")`, none in per-frame paths. |

Examples: `references/patterns.md`.
