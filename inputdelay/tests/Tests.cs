using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using InputDelay;
using Xunit;

sealed class FakeSystem : ISystem
{
    public Dictionary<string, object> Reg = [];
    public int[] Mouse = [6, 10, 1];
    public bool Filter = true, Stubborn;
    public int Delay = 1, Speed = 20;
    public Guid Plan = Guid.NewGuid();
    public Dictionary<Guid, int> Usb = [];
    public int? GetDword(string k, string n) => Reg.TryGetValue(n, out var v) ? (int)v : null;
    public void SetDword(string k, string n, int? v) { if (v is null) Reg.Remove(n); else Reg[n] = v; }
    public string? GetText(string k, string n) => Reg.TryGetValue(n, out var v) ? (string)v : null;
    public void SetText(string k, string n, string? v) { if (v is null) Reg.Remove(n); else Reg[n] = v; }
    public int[] GetMouse() => Mouse;
    public void SetMouse(int[] v) => Mouse = v;
    public bool GetFilterKeys() => Filter;
    public void SetFilterKeys(bool on) { if (!Stubborn) Filter = on; }
    public int GetKeyboardDelay() => Delay;
    public void SetKeyboardDelay(int v) => Delay = v;
    public int GetKeyboardSpeed() => Speed;
    public void SetKeyboardSpeed(int v) => Speed = v;
    public Guid GetPowerPlan() => Plan;
    public int GetUsbSuspend(Guid p) => Usb.GetValueOrDefault(p, 1);
    public void SetUsbSuspend(Guid p, int v) => Usb[p] = v;
    public bool IsWindows11 { get; set; } = true;
}

public class SettingTests
{
    readonly FakeSystem sys = new();
    readonly string path = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString(), "backup.json");
    Tweaker New() => new(path);
    Setting Get(string id) => Catalog.Toggles(sys).Single(s => s.Id == id);

    [Fact]
    public void Every_setting_applies_and_undoes_to_the_exact_original()
    {
        sys.Reg["HistoricalCaptureEnabled"] = 1;
        sys.Reg["AutoGameModeEnabled"] = 0;
        foreach (var s in Catalog.Toggles(sys))
        {
            var before = s.Read();
            Assert.False(s.IsGood(before), s.Id);
            New().Apply(s);
            Assert.True(s.IsGood(s.Read()), s.Id);
            New().Undo(s); // a fresh Tweaker: undo survives a restart
            Assert.Equal(before, s.Read());
            Assert.False(New().CanUndo(s));
        }
        Assert.False(sys.Reg.ContainsKey("DirectXUserGlobalSettings"));
    }

    [Fact]
    public void Missing_values_count_as_the_Windows_default()
    {
        Assert.True(Get("recording").IsGood(Get("recording").Read()));
        Assert.True(Get("gamemode").IsGood(Get("gamemode").Read()));
        Assert.False(Get("windowed").IsGood(Get("windowed").Read()));
    }

    [Fact]
    public void Second_change_keeps_the_first_original()
    {
        var s = Catalog.RepeatDelay(sys);
        New().Apply(s, "3");
        New().Apply(s, "0");
        New().Undo(s);
        Assert.Equal(1, sys.Delay);
    }

    [Fact]
    public void Usb_undo_restores_each_power_plan_it_touched()
    {
        var first = sys.Plan;
        New().Apply(Get("usb"));
        var second = sys.Plan = Guid.NewGuid();
        New().Apply(Get("usb"));
        New().Undo(Get("usb"));
        Assert.Equal(1, sys.Usb[first]);
        Assert.Equal(1, sys.Usb[second]);
    }

    [Fact]
    public void Change_that_does_not_stick_is_reported_and_leaves_no_undo()
    {
        sys.Stubborn = true;
        Assert.Throws<InvalidOperationException>(() => New().Apply(Get("filterkeys")));
        Assert.False(New().CanUndo(Get("filterkeys")));
    }

    [Fact]
    public void Nothing_changes_when_the_backup_cannot_be_used()
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        File.WriteAllText(path, "{broken");
        Assert.Throws<InvalidOperationException>(() => New().Apply(Get("filterkeys")));
        Assert.True(sys.Filter);
        Assert.Equal("{broken", File.ReadAllText(path));
    }

    [Fact]
    public void DirectX_options_keep_their_neighbours()
    {
        Assert.Equal("VRROptimizeEnable=1;SwapEffectUpgradeEnable=1;",
            Catalog.SetField("SwapEffectUpgradeEnable=0;VRROptimizeEnable=1;", "SwapEffectUpgradeEnable", "1"));
        Assert.Equal("VRROptimizeEnable=1;",
            Catalog.SetField("VRROptimizeEnable=1;SwapEffectUpgradeEnable=1;", "SwapEffectUpgradeEnable", ""));
    }
}

public class PollingTests
{
    static List<double> Reports(double hz, double seconds, double from = 0) =>
        Enumerable.Range(0, (int)(hz * seconds)).Select(i => from + i / hz).ToList();

    [Theory]
    [InlineData(125)]
    [InlineData(500)]
    [InlineData(1000)]
    [InlineData(8000)]
    public void Finds_the_rate(int hz) => Assert.Equal(hz, PollingMeter.Measure(Reports(hz, 4)));

    [Fact]
    public void Pauses_do_not_lower_the_rate() =>
        Assert.Equal(1000, PollingMeter.Measure([.. Reports(1000, 1), .. Reports(1000, 1, 3)]));

    [Fact]
    public void Too_little_movement_gives_no_answer()
    {
        Assert.Null(PollingMeter.Measure([]));
        Assert.Null(PollingMeter.Measure(Reports(1000, 0.3)));
    }
}

/// <summary>Real Windows round trips. They put back what they found. Skipped by early return elsewhere.</summary>
public class WindowsTests
{
    [Fact]
    public void Real_settings_apply_and_undo()
    {
        if (!OperatingSystem.IsWindows()) return;
        var sys = new WindowsSystem();
        var t = new Tweaker(Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString(), "b.json"));
        foreach (var s in Catalog.Toggles(sys))
        {
            string before;
            try { before = s.Read(); } catch (NotSupportedException e) { Console.WriteLine($"{s.Id}: {e.Message}"); continue; }
            t.Apply(s);
            Assert.True(s.IsGood(s.Read()), s.Id);
            t.Undo(s);
            Assert.Equal(before, s.Read());
            Console.WriteLine($"{s.Id}: ok, was '{before}'");
        }
        foreach (var (s, v) in new[] { (Catalog.RepeatDelay(sys), "2"), (Catalog.RepeatSpeed(sys), "12") })
        {
            var before = s.Read();
            t.Apply(s, v);
            Assert.Equal(v, s.Read());
            t.Undo(s);
            Assert.Equal(before, s.Read());
        }
        // Starting from "bad" values proves the write path, not only the "already good" one.
        var filter = sys.GetFilterKeys();
        try
        {
            sys.SetFilterKeys(true);
            Assert.True(sys.GetFilterKeys());
            t.Apply(Catalog.Toggles(sys)[0]);
            Assert.False(sys.GetFilterKeys());
        }
        finally { sys.SetFilterKeys(filter); }
    }
}
