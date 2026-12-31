using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;

namespace InputDelay;

/// <summary>The Windows calls the app needs. Reads throw NotSupportedException when Windows lacks the setting.</summary>
public interface ISystem
{
    int? GetDword(string key, string name);
    void SetDword(string key, string name, int? value);
    string? GetText(string key, string name);
    void SetText(string key, string name, string? value);
    int[] GetMouse();
    void SetMouse(int[] thresholdsAndAccel);
    bool GetFilterKeys();
    void SetFilterKeys(bool on);
    int GetKeyboardDelay();
    void SetKeyboardDelay(int step);
    int GetKeyboardSpeed();
    void SetKeyboardSpeed(int step);
    Guid GetPowerPlan();
    int GetUsbSuspend(Guid plan);
    void SetUsbSuspend(Guid plan, int value);
    bool IsWindows11 { get; }
}

/// <summary>One Windows setting. Values travel as text so that they can be backed up; "" means "not set".</summary>
public sealed record Setting(
    string Id, string Title, string Detail,
    Func<string> Read, Action<string> Write,
    string Target, Func<string, bool> IsGood)
{
    /// <summary>Where the setting lives, when that can change (the active power plan).</summary>
    public Func<string> Scope { get; init; } = () => "";
    public Action<string, string>? WriteScoped { get; init; }
    public string BackupKey() => Scope() is { Length: > 0 } s ? $"{Id}:{s}" : Id;
}

public static class Catalog
{
    const string GameDvr = @"Software\Microsoft\Windows\CurrentVersion\GameDVR";
    const string GameBar = @"Software\Microsoft\GameBar";
    const string DirectX = @"Software\Microsoft\DirectX\UserGpuPreferences";

    static string Str(int? v) => v?.ToString() ?? "";
    static int? Num(string v) => v == "" ? null : int.Parse(v);

    public static List<Setting> Toggles(ISystem s) =>
    [
        new("filterkeys", "Filter Keys off",
            "Filter Keys can hold back or ignore quick key presses.",
            () => s.GetFilterKeys() ? "1" : "0", v => s.SetFilterKeys(v == "1"),
            "0", v => v == "0"),
        new("usb", "USB power saving off",
            "Keeps the keyboard and mouse from sleeping while plugged in to power.",
            () => s.GetUsbSuspend(s.GetPowerPlan()).ToString(),
            v => s.SetUsbSuspend(s.GetPowerPlan(), int.Parse(v)),
            "0", v => v == "0")
        {
            Scope = () => s.GetPowerPlan().ToString(),
            WriteScoped = (plan, v) => s.SetUsbSuspend(Guid.Parse(plan), int.Parse(v)),
        },
        new("recording", "Background recording off",
            "Stops Windows from recording gameplay all the time. Manual clips still work.",
            () => Str(s.GetDword(GameDvr, "HistoricalCaptureEnabled")),
            v => s.SetDword(GameDvr, "HistoricalCaptureEnabled", Num(v)),
            "0", v => v is "" or "0"),
        new("gamemode", "Game Mode on",
            "Windows puts the game ahead of background work.",
            () => Str(s.GetDword(GameBar, "AutoGameModeEnabled")),
            v => s.SetDword(GameBar, "AutoGameModeEnabled", Num(v)),
            "1", v => v != "0"),
        new("windowed", "Windowed game optimization",
            "Cuts display delay in some borderless games. Restart the game after.",
            () => s.IsWindows11
                ? GetField(s.GetText(DirectX, "DirectXUserGlobalSettings"), "SwapEffectUpgradeEnable")
                : throw new NotSupportedException("Needs Windows 11"),
            v => s.SetText(DirectX, "DirectXUserGlobalSettings",
                SetField(s.GetText(DirectX, "DirectXUserGlobalSettings"), "SwapEffectUpgradeEnable", v)),
            "1", v => v == "1"),
        new("accel", "Mouse acceleration off",
            "Same hand movement, same aim. This is for accuracy, not delay.",
            () => string.Join(',', s.GetMouse()),
            v => s.SetMouse(v.Split(',').Select(int.Parse).ToArray()),
            "0,0,0", v => v.EndsWith(",0")),
    ];

    public static Setting RepeatDelay(ISystem s) => new("repeatdelay", "Key repeat delay",
        "How long you hold a key before it repeats.",
        () => s.GetKeyboardDelay().ToString(), v => s.SetKeyboardDelay(int.Parse(v)), "0", _ => true);

    public static Setting RepeatSpeed(ISystem s) => new("repeatspeed", "Key repeat speed",
        "How fast a held key repeats.",
        () => s.GetKeyboardSpeed().ToString(), v => s.SetKeyboardSpeed(int.Parse(v)), "31", _ => true);

    // Windows keeps several options in one string: "VRROptimizeEnable=0;SwapEffectUpgradeEnable=1;"
    public static string GetField(string? text, string name) =>
        (text ?? "").Split(';').Select(p => p.Trim().Split('=', 2))
            .FirstOrDefault(p => p.Length == 2 && p[0] == name)?[1] ?? "";

    public static string? SetField(string? text, string name, string value)
    {
        var parts = (text ?? "").Split(';', StringSplitOptions.RemoveEmptyEntries)
            .Where(p => p.Trim().Split('=')[0] != name).ToList();
        if (value != "") parts.Add($"{name}={value}");
        return parts.Count == 0 ? null : string.Join(';', parts) + ";";
    }
}

/// <summary>Applies settings, keeping the first original value of each on disk so that undo survives restarts.</summary>
public sealed class Tweaker(string backupPath)
{
    public Dictionary<string, string> Backup()
    {
        if (!File.Exists(backupPath)) return [];
        try { return JsonSerializer.Deserialize(File.ReadAllText(backupPath), BackupJson.Default.DictionaryStringString) ?? []; }
        catch (JsonException)
        {
            throw new InvalidOperationException($"The saved originals can't be read. Move this file away, then try again: {backupPath}");
        }
    }

    void Save(Dictionary<string, string> backup)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(backupPath)!);
        var temp = backupPath + ".tmp";
        File.WriteAllText(temp, JsonSerializer.Serialize(backup, BackupJson.Default.DictionaryStringString));
        File.Move(temp, backupPath, overwrite: true);
    }

    static bool Owns(Setting s, string key) => key == s.Id || key.StartsWith(s.Id + ":");

    public bool CanUndo(Setting s) => Backup().Keys.Any(k => Owns(s, k));

    public void Apply(Setting s, string? value = null)
    {
        value ??= s.Target;
        var before = s.Read();
        if (before == value) return;
        var backup = Backup();
        var added = backup.TryAdd(s.BackupKey(), before);
        if (added) Save(backup);
        try
        {
            s.Write(value);
            if (s.Read() != value) throw new InvalidOperationException("Windows didn't keep the change.");
        }
        catch
        {
            // Keep the saved original unless the old value is really back.
            try { s.Write(before); } catch { }
            if (added && s.Read() == before) { backup.Remove(s.BackupKey()); Save(backup); }
            throw;
        }
    }

    public void Undo(Setting s)
    {
        var backup = Backup();
        foreach (var key in backup.Keys.Where(k => Owns(s, k)).ToList())
        {
            if (key.Length > s.Id.Length && s.WriteScoped is { } write) write(key[(s.Id.Length + 1)..], backup[key]);
            else s.Write(backup[key]);
            backup.Remove(key);
            Save(backup);
        }
    }
}

[System.Text.Json.Serialization.JsonSerializable(typeof(Dictionary<string, string>))]
partial class BackupJson : System.Text.Json.Serialization.JsonSerializerContext;
