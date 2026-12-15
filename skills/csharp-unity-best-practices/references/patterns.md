# C# and Unity patterns

Code examples for each rule in `SKILL.md`. The underlying principles are language-agnostic. See the **type-system-discipline** and **boundary-discipline** principle skills.

The examples target C# 9 and .NET Standard 2.1, the range Unity compiles. A block with `using UnityEngine;` needs the engine. Every other block builds as plain .NET with nullable reference types on.

## Closed variants

Model variants as an abstract record with a private constructor and sealed nested cases.

```csharp
// Don't. A flag plus nullable fields lets contradictory states exist.
public sealed class MoveOutcome
{
    public bool Ok;
    public Cell? To;
    public string? Error;
}
```

```csharp
public readonly struct Cell
{
    public Cell(int x, int y)
    {
        X = x;
        Y = y;
    }

    public int X { get; }
    public int Y { get; }
}

public enum MoveRejection
{
    Blocked,
    OutOfRange,
    NotYourTurn,
}

public abstract record MoveResult
{
    private MoveResult() { }

    public sealed record Moved(Cell To) : MoveResult;
    public sealed record Rejected(MoveRejection Reason) : MoveResult;
}
```

The private constructor stops a plain `record X : MoveResult` outside its body. A derived record can still reach the protected copy constructor, so the set is closed by convention, not by the compiler. Records also give value equality, which tests lean on.

## Wrapped primitives

Wrap a primitive when two arguments share its type but mean different things. Create it once at the boundary. C# 9 has no `record struct`, so write the equality by hand.

```csharp
// Don't. Swap the two ids and it still compiles.
public static class Trade
{
    public static void Give(int fromPlayer, int toPlayer, int gold) { }
}
```

```csharp
using System;

public readonly struct PlayerId : IEquatable<PlayerId>
{
    private readonly int value;

    private PlayerId(int value) => this.value = value;

    public static bool TryParse(int raw, out PlayerId id)
    {
        id = raw > 0 ? new PlayerId(raw) : default;
        return raw > 0;
    }

    public bool Equals(PlayerId other) => value == other.value;
    public override bool Equals(object? obj) => obj is PlayerId other && Equals(other);
    public override int GetHashCode() => value;
    public override string ToString() => $"player:{value}";
}
```

`default(PlayerId)` still exists, as for every struct. Treat it as "no player", or use a sealed class when that hole matters. Don't wrap by reflex: a lone `int` count stays an `int`.

## Constructive modeling

Build the type from parts that are all legal instead of checking a loose type at runtime.

```csharp
// Don't. A comment holds the invariant.
public readonly struct BuffSpan
{
    public BuffSpan(long startTick, long endTick)
    {
        StartTick = startTick;
        EndTick = endTick; // must be >= StartTick
    }

    public long StartTick { get; }
    public long EndTick { get; }
}
```

```csharp
public readonly struct BuffWindow
{
    public BuffWindow(long startTick, uint durationTicks)
    {
        StartTick = startTick;
        DurationTicks = durationTicks;
    }

    public long StartTick { get; }
    public uint DurationTicks { get; }
    public long EndTick => StartTick + DurationTicks;

    public bool Covers(long tick) => tick >= StartTick && tick < EndTick;
}
```

Keep `List<T>` while every operation on it stays total, as a sum over an empty list is 0. Strengthen only where the loose type forces `!`, a cast, or a "can't happen" throw.

## Records need `IsExternalInit`

Records and `init` setters compile to a type that Unity's .NET Standard 2.1 profile doesn't ship. Without it the build fails with CS0518. Declare it once in each assembly that uses records.

```csharp
namespace System.Runtime.CompilerServices
{
    internal static class IsExternalInit { }
}
```

## Nullable reference types

Turn them on for every assembly so the compiler tracks which references may be `null`. In Unity, put the switches in `Assets/csc.rsp`:

```text
-nullable:enable
-warnaserror:CS8509
-nowarn:CS8524
```

The last two lines serve **Exhaustive switches** below. An assembly with its own `.asmdef` may not read the root file, so put the same `csc.rsp` next to that `.asmdef` and check that a missing enum case fails its build. For one file, `#nullable enable` at the top does the same.

```csharp
// Don't. The signature promises a name and the body hands back null.
public sealed class Inventory
{
    public string NameAt(int slot) => null;
}
```

```csharp
using System.Collections.Generic;

public sealed class Inventory
{
    private readonly Dictionary<int, string> names = new Dictionary<int, string>();

    public string? NameAt(int slot) => names.TryGetValue(slot, out var name) ? name : null;
}
```

`!` silences the check, so it is a cast in disguise. The one exception is an inspector-assigned field, `[SerializeField] private Rigidbody body = null!;`, which Unity fills before `Awake`.

## Parse at the boundary

The serializer (`JsonUtility`, Newtonsoft, a ScriptableObject) fills a DTO whose every field may be missing or wrong. Parse it once into a domain type. Inside the rules, trust the type.

```csharp
using System;

[Serializable]
public sealed class UnitRow
{
    public string? id;
    public int hp;
    public int speed;
}

public sealed record UnitStats(string Id, int Hp, int Speed);

public abstract record Parsed<T>
{
    private Parsed() { }

    public sealed record Ok(T Value) : Parsed<T>;
    public sealed record Failed(string Reason) : Parsed<T>;
}

public static class UnitStatsParser
{
    public static Parsed<UnitStats> Parse(UnitRow row)
    {
        if (string.IsNullOrEmpty(row.id)) return new Parsed<UnitStats>.Failed("unit row has no id");
        if (row.hp <= 0) return new Parsed<UnitStats>.Failed($"unit {row.id}: hp must be positive");
        if (row.speed < 0) return new Parsed<UnitStats>.Failed($"unit {row.id}: speed can't be negative");
        return new Parsed<UnitStats>.Ok(new UnitStats(row.id, row.hp, row.speed));
    }
}
```

A save file carries a version number, and its parse runs inside a `try`/`catch` that turns a corrupt file into a `Failed`. Don't re-validate deeper in the call chain.

## Patterns over casts

From best to last resort:

1. Switch expression with type and property patterns.
2. `is T x` pattern.
3. `as T` plus a null check.
4. `(T)x` cast, only after something proved the type.

```csharp
// Don't. Throws InvalidCastException when the target is a wall.
public static class Strike
{
    public static void Hit(Entity target) => ((Unit)target).TakeDamage(3);
}
```

```csharp
public abstract class Entity { }

public sealed class Unit : Entity
{
    public bool Shielded { get; set; }
    public int Hp { get; private set; } = 10;

    public void TakeDamage(int amount) => Hp -= amount;
}

public sealed class Wall : Entity
{
    public bool Breakable { get; set; }
}

public static class Damage
{
    public static int To(Entity target, int baseDamage) => target switch
    {
        Unit { Shielded: true } => baseDamage / 2,
        Unit => baseDamage,
        Wall { Breakable: true } => baseDamage,
        _ => 0,
    };
}
```

## Exhaustive switches

Switch on an enum with no discard arm. With CS8509 an error, adding `MoveRejection.Stunned` breaks every switch that misses it. CS8524 fires on every enum switch, because an enum can hold an unnamed value such as `(MoveRejection)7`, so it is silenced.

```csharp
// Don't. NotYourTurn is missing. CS8509 says so; a `_ =>` arm would hide it.
public static class MoveTextLoose
{
    public static string Describe(MoveRejection reason) => reason switch
    {
        MoveRejection.Blocked => "Something is in the way.",
        MoveRejection.OutOfRange => "Too far.",
    };
}
```

```csharp
public static class MoveText
{
    public static string Describe(MoveRejection reason) => reason switch
    {
        MoveRejection.Blocked => "Something is in the way.",
        MoveRejection.OutOfRange => "Too far.",
        MoveRejection.NotYourTurn => "Wait for your turn.",
    };
}
```

C# 9 can't prove a record hierarchy complete, so a switch over `MoveResult` always needs a discard arm. Make that arm throw, and give each case a test.

```csharp
using System;

public static class MoveLog
{
    public static string Describe(MoveResult result) => result switch
    {
        MoveResult.Moved moved => $"moved to {moved.To.X},{moved.To.Y}",
        MoveResult.Rejected rejected => $"rejected: {rejected.Reason}",
        _ => throw new InvalidOperationException($"unhandled {result.GetType().Name}"),
    };
}
```

## Rejections are values

An expected failure is part of the rules, so it is a return value. An exception means a bug or broken input.

```csharp
// Don't. A normal game outcome thrown and caught for flow control.
using System;

public sealed class InvalidMoveException : Exception { }

public static class Turn
{
    public static string Play(Func<Cell> move)
    {
        try { move(); return "moved"; }
        catch (InvalidMoveException) { return "blocked"; }
    }
}
```

```csharp
using System;

public sealed class Board
{
    private readonly bool[,] walls;

    public Board(bool[,] walls) => this.walls = walls;

    public MoveResult Move(Cell from, Cell to, int range)
    {
        var inBounds = to.X >= 0 && to.Y >= 0 && to.X < walls.GetLength(0) && to.Y < walls.GetLength(1);
        if (!inBounds) return new MoveResult.Rejected(MoveRejection.OutOfRange);
        if (Math.Abs(to.X - from.X) + Math.Abs(to.Y - from.Y) > range) return new MoveResult.Rejected(MoveRejection.OutOfRange);
        if (walls[to.X, to.Y]) return new MoveResult.Rejected(MoveRejection.Blocked);
        return new MoveResult.Moved(to);
    }
}
```

## Engine-free rules

Rules sit in their own assembly that can't see the engine. The view assembly references it, never the other way.

```json
{
    "name": "Game.Rules",
    "references": [],
    "noEngineReferences": true
}
```

A `using UnityEngine;` in that folder then fails to compile. If a server shares the code, keep it inside what both sides compile: C# 9 and .NET Standard 2.1 APIs.

## Seeded randomness

Rules take their generator as an argument, seeded from the match. A replay or a server then rolls the same numbers. `System.Random` doesn't promise the same sequence for a seed across runtimes, so rules that must agree with a server carry their own small generator.

```csharp
// Don't. A hidden global; two runs of the same match roll differently.
using System;

public static class Loot
{
    private static readonly Random Shared = new Random();

    public static int Roll(int count) => Shared.Next(count);
}
```

```csharp
using System;

public sealed class Rng
{
    private ulong state;

    public Rng(ulong seed) => state = seed;

    // SplitMix64: a fixed algorithm, so every runtime rolls the same sequence.
    public ulong NextUInt64()
    {
        var z = state += 0x9E3779B97F4A7C15UL;
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9UL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBUL;
        return z ^ (z >> 31);
    }

    // Modulo bias is below 2^-33 for any int range.
    public int Next(int maxExclusive)
    {
        if (maxExclusive <= 0) throw new ArgumentOutOfRangeException(nameof(maxExclusive));
        return (int)(NextUInt64() % (ulong)maxExclusive);
    }
}

public static class LootTable
{
    public static int Roll(Rng rng, int count) => rng.Next(count);
}
```

`Rng` is a class on purpose. A mutable struct copied into an argument would roll the same numbers again.

## Time as ticks

Rules count whole ticks. The view turns frame time into ticks.

```csharp
// Don't. Reads engine time inside a rule; float drift and untestable.
using UnityEngine;

public sealed class CooldownLoose
{
    private float remaining;

    public void Update() => remaining -= Time.deltaTime;
}
```

```csharp
public sealed class Cooldown
{
    private readonly uint lengthTicks;
    private uint remainingTicks;

    public Cooldown(uint lengthTicks) => this.lengthTicks = lengthTicks;

    public bool Ready => remainingTicks == 0;

    public void Start() => remainingTicks = lengthTicks;

    public void Tick()
    {
        if (remainingTicks > 0) remainingTicks--;
    }
}
```

```csharp
using UnityEngine;

public sealed class CooldownView : MonoBehaviour
{
    private const float SecondsPerTick = 0.05f;
    [SerializeField] private uint lengthTicks = 40;
    private Cooldown cooldown = null!;
    private float carry;

    private void Awake() => cooldown = new Cooldown(lengthTicks);

    private void Update()
    {
        carry += Time.deltaTime;
        while (carry >= SecondsPerTick)
        {
            carry -= SecondsPerTick;
            cooldown.Tick();
        }
    }
}
```

## No static mutable state

```csharp
// Don't. Survives into the next match, and into the next Play Mode run when domain reload is off.
public static class Score
{
    public static int Total;
}
```

```csharp
public sealed class MatchState
{
    public int Score { get; private set; }

    public void Add(int points) => Score += points;
}
```

`static readonly` data that never changes, and `const`, are fine.

## Numbers in data

```csharp
// Don't. Tuning a sword means a code change and a rebuild.
public static class Sword
{
    public const int Damage = 7;
}
```

Keep the number in a data file. In Unity a ScriptableObject is the usual home, and it hands the rules a parsed type.

```csharp
using UnityEngine;

[CreateAssetMenu(menuName = "Game/Unit")]
public sealed class UnitAsset : ScriptableObject
{
    [SerializeField] private string id = "";
    [SerializeField] private int hp = 10;
    [SerializeField] private int speed = 3;

    public Parsed<UnitStats> ToRules() =>
        UnitStatsParser.Parse(new UnitRow { id = id, hp = hp, speed = speed });
}
```

## Thin MonoBehaviours, cached lookups, no per-frame allocation

```csharp
// Don't
using System.Linq;
using UnityEngine;

public class Player : MonoBehaviour
{
    public int hp = 10;                                    // anything can write it

    private void Update()
    {
        var body = GetComponent<Rigidbody>();              // lookup every frame
        var enemies = FindObjectsOfType<Enemy>();          // scene search plus array every frame
        foreach (var e in enemies.Where(e => e.alive))     // LINQ plus closure allocation
            if (Vector3.Distance(e.transform.position, body.position) < 2f)
                hp -= e.damage;                            // a game rule inside the view
        Debug.Log("HP: " + hp);                            // string every frame
    }
}
```

```csharp
using UnityEngine;

public sealed class UnitView : MonoBehaviour
{
    [SerializeField] private Rigidbody body = null!;
    [SerializeField] private HealthBar healthBar = null!;
    private int shownHp = -1;

    public void Render(int hp, Cell cell)
    {
        body.MovePosition(new Vector3(cell.X, 0f, cell.Y));
        if (hp == shownHp) return;
        shownHp = hp;
        healthBar.Show(hp);
    }
}
```

The rules decide damage. The view draws what they return and only touches the UI when the value changed. When a lookup can't come from the inspector, do it once in `Awake`. For physics queries, call `Physics.OverlapSphereNonAlloc` with a buffer allocated once.

## Unity null

`UnityEngine.Object` overloads `==`, so a destroyed object equals `null`. `?.`, `??`, `is null` and `is not null` use the real reference and miss it.

```csharp
// Don't. After Destroy(target) both lines still reach the dead object.
using UnityEngine;

public sealed class Aim : MonoBehaviour
{
    [SerializeField] private Transform? target;

    private void LateUpdate()
    {
        var where = target?.position;
        var focus = target ?? transform;
    }
}
```

```csharp
using UnityEngine;

public sealed class Aim : MonoBehaviour
{
    [SerializeField] private Transform? target;

    private void LateUpdate()
    {
        var focus = target != null ? target : transform;
        transform.LookAt(focus.position);
    }
}
```

## No threads on Web

Web builds run on one thread. `Thread`, `Task.Run`, `Parallel` and the thread pool fail there, and `.Result` or `.Wait()` hangs the page.

```csharp
// Don't
using System.Threading.Tasks;
using UnityEngine;

public sealed class PathRequest : MonoBehaviour
{
    private async void Start() => await Task.Run(() => Pathfinder.Solve());
}
```

```csharp
using System.Collections;
using UnityEngine;

public sealed class PathRequest : MonoBehaviour
{
    private IEnumerator Start()
    {
        var search = new PathSearch();
        while (!search.Step(maxNodes: 200)) yield return null;
    }
}
```

Each frame expands a bounded number of nodes, so the search spreads across frames on the main thread.

## Real tests

Don't mock what you can run. Engine-free rules run under plain `dotnet test`: a test project compiles the rules folder's files directly.

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <LangVersion>9.0</LangVersion>
    <Nullable>enable</Nullable>
    <WarningsAsErrors>CS8509</WarningsAsErrors>
    <NoWarn>$(NoWarn);CS8524</NoWarn>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="../Assets/Game/Rules/**/*.cs" />
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.*" />
    <PackageReference Include="NUnit" Version="4.*" />
    <PackageReference Include="NUnit3TestAdapter" Version="5.*" />
  </ItemGroup>
</Project>
```

```csharp
using NUnit.Framework;

public sealed class BoardTests
{
    [Test]
    public void Moving_into_a_wall_is_rejected_as_blocked()
    {
        var board = new Board(new bool[,] { { false, true }, { false, false } });

        var result = board.Move(new Cell(0, 0), new Cell(0, 1), range: 2);

        Assert.That(result, Is.EqualTo(new MoveResult.Rejected(MoveRejection.Blocked)));
    }

    [Test]
    public void The_same_seed_rolls_the_same_loot()
    {
        var first = new Rng(42);
        var second = new Rng(42);

        Assert.That(LootTable.Roll(first, 100), Is.EqualTo(LootTable.Roll(second, 100)));
    }
}
```

Code that needs the engine goes to the Unity Test Framework. Use Edit Mode for components and assets, and Play Mode (`[UnityTest]` returning `IEnumerator`) only when the test needs frames, physics or a scene.

## Structured logs

Rules can't log, since they don't see the engine. They return results, and the view logs them with an event name and the ids to debug from.

```csharp
// Don't
using UnityEngine;

public static class MoveLogLoose
{
    public static void Report() => Debug.Log("move failed");
}
```

```csharp
using UnityEngine;

public static class MoveReport
{
    public static void Log(string matchId, PlayerId player, long tick, MoveResult result) =>
        Debug.Log($"move match={matchId} player={player} tick={tick} result={MoveLog.Describe(result)}");
}
```

Keep logging out of per-frame paths in shipped builds.
