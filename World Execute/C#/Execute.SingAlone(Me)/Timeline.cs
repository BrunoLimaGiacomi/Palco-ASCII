using System.Runtime.InteropServices;
using System;
using C = System.ConsoleColor;

namespace Execute.SingAlone_Me_
{
    internal static class Timeline
    {
        // Local stage props only. Freeze at launch so a seek repeats the gag.
        private static readonly int Threads = Environment.ProcessorCount;
        private static readonly int Hour = DateTime.Now.Hour;
        private static readonly int Bits = Environment.Is64BitOperatingSystem ? 64 : 32;

        private static class Machine
        {
            [System.Runtime.InteropServices.DllImport("kernel32.dll")]
            private static extern bool GetPhysicallyInstalledSystemMemory(out ulong kib);

            internal static readonly string User;
            internal static readonly string Cpu;
            internal static readonly string Ram;

            [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
            private struct Display
            {
                public int Size;
                [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string Name;
                [MarshalAs(UnmanagedType.ByValTStr, SizeConst=128)] public string Model;
                public int Flags;
                [MarshalAs(UnmanagedType.ByValTStr, SizeConst=128)] public string Id;
                [MarshalAs(UnmanagedType.ByValTStr, SizeConst=128)] public string Key;
            }

            [DllImport("user32.dll", CharSet=CharSet.Unicode)]
            private static extern bool EnumDisplayDevices(string name, int index, ref Display device, int flags);

            private static string PrimaryGpu()
            {
                Display device = new Display { Size = Marshal.SizeOf(typeof(Display)) };
                for (int i=0; EnumDisplayDevices(null, i, ref device, 0); i++)
                    if ((device.Flags & 4) != 0) return Clean(device.Model, 44);
                return "n/a";
            }

            internal static readonly string[] Panel;
            static Machine()
            {
                User = "player";
                try
                {
                    string name = Environment.UserName;
                    if (!String.IsNullOrWhiteSpace(name) && !name.Contains("@"))
                        User = Clean(name, 22);
                }
                catch (Exception) { /* Keep the guest account. */ }
                try
                {
                    string model = Microsoft.Win32.Registry.GetValue(
                        @"HKEY_LOCAL_MACHINE\HARDWARE\DESCRIPTION\System\CentralProcessor\0",
                        "ProcessorNameString", null) as string;
                    if (!String.IsNullOrWhiteSpace(model))
                        Cpu = Clean(model.Replace("(R)", "").Replace("(TM)", ""), 48);
                }
                catch (Exception) { /* Registry access is optional. */ }
                try
                {
                    ulong kib;
                    if (GetPhysicallyInstalledSystemMemory(out kib) && kib > 0)
                        Ram = (kib / 1048576.0).ToString("0.#") + " GiB";
                }
                catch (EntryPointNotFoundException) { }
                catch (DllNotFoundException) { }
                string host = "localhost", gpu = "n/a", build = "n/a", os = "Windows";
                try { host = Clean(Environment.MachineName, 24); }
                catch (InvalidOperationException) { }
                try { gpu = PrimaryGpu(); }
                catch (ExternalException) { }
                try
                {
                    const string nt = @"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion";
                    build = Convert.ToString(Microsoft.Win32.Registry.GetValue(nt, "CurrentBuildNumber", "n/a"));
                    int n;
                    if (int.TryParse(build, out n) && n >= 10240)
                        os += n >= 22000 ? " 11" : " 10";
                    os += " " + Microsoft.Win32.Registry.GetValue(nt, "DisplayVersion", "");
                }
                catch (Exception) { /* Optional Windows version details. */ }
                string terminal = String.IsNullOrEmpty(Environment.GetEnvironmentVariable("WT_SESSION"))
                    ? "Windows Console" : "Windows Terminal";
                Panel = new[] {
                    User + "@" + host, "--------------------------",
                    "OS: " + os + " (" + Bits + "-bit)", "Host: " + host,
                    "Build: " + build, "RAM: " + (Ram ?? "n/a"),
                    "Terminal: " + terminal, "CPU: " + (Cpu ?? Threads + " threads"),
                    "GPU: " + gpu, "User: " + User, "Threads: " + Threads
                };
            }

            private static string Clean(string value, int limit)
            {
                string text = System.Text.RegularExpressions.Regex.Replace(
                    value, @"[\p{C}\s]+", " ").Trim();
                return text.Length <= limit ? text : text.Substring(0, limit-3) + "...";
            }
        }

        internal static bool Personal(bool preview)
        {
            return !preview && Environment.GetEnvironmentVariable("PALCO_PRIVATE") != "1";
        }

        internal static string[] BootArt(string name, int width)
        {
            string[] logo = Lyrics.Read(name);
            string[] panel = Machine.Panel;
            string[] lines = new string[panel.Length];
            for (int i=0; i<lines.Length; i++)
            {
                string mark = width >= 78 ? logo[i].Substring(0, 44) + "    " : "";
                lines[i] = mark + panel[i];
            }
            return lines;
        }
        private static string Aside(double t, bool personal)
        {
            if (personal)
            {
                if (t < 3.6)
                    return "login(" + Machine.User + ")  // heart access granted";
                if (t < 7.19 && Machine.Cpu != null)
                    return "cpu.detect() -> " + Machine.Cpu;
                if (t >= 16.04 && t < 20.2 && Machine.Ram != null)
                    return "ram = " + Machine.Ram + "  // all that memory, yet I only remember you";
                if (t >= 113 && t < 118)
                    return "repair(heart, " + Threads + " threads)  // missing you, " + Machine.User;
            }
            if (t >= 7.19 && t < 10.90)
                return "cpu.threads = " + Threads + "  // " + Threads + " ways to think of you";
            if (t >= 12.47 && t < 16.04)
                return "clock.hour = " + Hour + (Hour < 6 ? "  // sleep() is an option too" :
                    Hour >= 22 ? "  // just one more song, right?" : "  // pausing productivity...");
            if (t >= 40.36 && t < 44)
                return "os.bits = " + Bits + "  // missing you still causes overflow";
            if (t >= 113 && t < 118)
                return "repair(heart, " + Threads + " threads)  // missing you";
            return "";
        }

        public const double Duration = 212.375;
        public static void Render(Stage stage, double t, bool preview, double level = -1)
        {
            stage.Clear();
            t = Math.Max(0, t);
            Cue[] score = Lyrics.Score;
            int index = 0;
            while (index+1 < score.Length && score[index+1].At <= t) index++;
            Cue cue = score[index];
            double elapsed = t - cue.At;
            double next = index+1 < score.Length ? score[index+1].At : Duration;
            double progress = Math.Min(1, elapsed/(next-cue.At));
            if (level < 0) level = .4 + .6*Math.Pow(Math.Cos((t-.27)*Math.PI*130/60), 6);
            if (cue.Art == "logoRhine" && Personal(preview)) Lyrics.Draw(stage, cue, t, progress, BootArt(cue.Art, stage.Width));
            else if (cue.Scene == Scene.Archive) Illustrations.Draw(stage, cue, t, progress, level);
            else
            {
                int first = index, last = index;
                while (first > 0 && score[first-1].Scene == cue.Scene) first--;
                while (last+1 < score.Length && score[last+1].Scene == cue.Scene) last++;
                double end = last+1 < score.Length ? score[last+1].At : Duration;
                double age = t-score[first].At;
                Scenes.Draw(stage, cue.Scene, t, age, Math.Min(1, age/(end-score[first].At)), level);
            }

            int w = stage.Width, h = stage.Height;
            bool fatal = cue.Scene == Scene.Fault || cue.Scene == Scene.Execute || cue.Scene == Scene.Final;
            C accent = fatal ? C.Red : C.Cyan;
            stage.Text(1, 0, "Mili  //  world.execute(me);", accent);
            string time = TimeSpan.FromSeconds(t).ToString(@"mm\:ss");
            string right = (preview && w >= 52 ? "PREVIEW  " : "") + time;
            stage.Text(w-right.Length-1, 0, right, C.Gray);
            string aside = Aside(t, Personal(preview));
            if (cue.Caption.Length <= w-2 && aside.Length > 0 && aside.Length <= w-2)
                stage.Center(h-3, aside, C.Magenta);
            string command = cue.Command;
            if (cue.Scene == Scene.Execute)
                command += "  //  " + (Scenes.Strike(t)+1).ToString("00") + " / 12";
            if (command.Length+4 > w) command = command.Substring(0, w-7) + "...";
            stage.Center(h-4, "> " + command, fatal ? C.Yellow : C.Green);
            string line = cue.Caption;
            if (line.Length == 0 && cue.Art == "generatingWorld1")
                line = "Generating world   " + (int)Math.Round(100*progress) + "%";
            int split = line.Length > w-2 ? line.LastIndexOf(' ', w-2) : -1;
            bool typewriter = cue.Scene == Scene.Archive && cue.Art != "generatingWorld1";
            int count = typewriter ? Math.Min(line.Length, 1+(int)(line.Length*progress*2.7)) : line.Length;
            line = line.Substring(0, count).PadRight(line.Length);
            if (split > 0)
            {
                stage.Center(h-3, line.Substring(0, split), C.White);
                stage.Center(h-2, line.Substring(split+1), C.White);
            }
            else stage.Center(h-2, line, C.White);
            int head = (int)(Math.Min(1,t/Duration)*(w-3));
            for (int i = 0; i < w-2; i++)
                stage.Put(i+1, h-1, i == head ? '>' : i < head ? '=' : '-', i <= head ? accent : C.DarkGray);
        }
    }
}
