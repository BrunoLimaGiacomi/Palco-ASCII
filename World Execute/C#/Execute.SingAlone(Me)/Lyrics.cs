using System;
using System.Collections.Generic;
using System.IO;
using C = System.ConsoleColor;

namespace Execute.SingAlone_Me_
{
    internal sealed class Cue
    {
        public readonly double At;
        public readonly string Caption, Command, Art;
        public readonly Scene Scene;

        public Cue(double at, string caption, string command, string art)
        {
            At = at;
            Caption = caption;
            Command = command;
            Art = art;
        }

        public Cue(double at, string caption, string command, Scene scene)
            : this(at, caption, command, null) { Scene = scene; }
    }

    internal static class Lyrics
    {
        // Each cue owns its text and drawing so seeking never needs to replay earlier cues.
        public static readonly Cue[] Score = {
            new Cue(0, "Switch on the power line", "power.on()", "logoRhine"),
            new Cue(1.33, "Remember to put on P R O T E C T I O N", "encryptEnigma()", "logoRhine"),
            new Cue(3.58, "Lay down your pieces", "world.addThing(me)", "createObject"),
            new Cue(5.16, "And let's begin object creation", "world.addThing(you)", "createObject"),
            new Cue(7.19, "Fill in my data parameters", "me.loadParameters()", "aiinstall3"),
            new Cue(9.75, "Initialization", "world.toggleValidity(false)", "getError"),
            new Cue(10.90, "Set up our new world", "World world = new World(5)", "newWorldSettings"),
            new Cue(12.47, "And let's begin the simulation", "world.activateSimulation()", "getServer"),
            new Cue(16.04, "", "world.generate()  //  SEED 03108891624980232", "generatingWorld1"),
            new Cue(29.28, "If I'm a set of points", "me.getDimension()", "getDimension"),
            new Cue(30.89, "Then I will give you my dimensions", "you.setDimension(me)", "getDimension"),
            new Cue(33.01, "If I'm a circle", "circle.radius = 5", "getCircumference"),
            new Cue(34.54, "Then I will give you my circumference", "me.getCircumference()", "getCircumference"),
            new Cue(36.77, "If I'm a sine wave", "y = sin(x)", "getTangent"),
            new Cue(38.27, "Then you can sit on all my tangents", "me.getTangents()", "getTangent"),
            new Cue(40.36, "If I approach infinity", "x -> infinity", Scene.Orbit),
            new Cue(41.92, "Then you can be my limitations", "you.applyLimitation(me, int.MaxValue)", Scene.Orbit),
            new Cue(44.04, "Switch my current to AC, to DC", "convert(AC, DC)", "AC2DC"),
            new Cue(47.27, "And then blind my vision", "me.toggleVision(false)", Scene.Eye),
            new Cue(49.11, "So dizzy, so dizzy", "world.disableWarnings()", Scene.Eye),
            new Cue(50.95, "Oh, we can travel", "world.setYear(-2332)", "newWorldSettings"),
            new Cue(52.99, "AD to BC", "world.setLocation(BABYLON)", "newWorldSettings"),
            new Cue(54.74, "And we can unite", "me.addLover(you)", "getDeeply"),
            new Cue(56.79, "So deeply, so deeply", "you.addLover(me)", "getDeeply"),
            new Cue(58.65, "If I can, if I can", "you.getAffections()", Scene.Pulse),
            new Cue(60.57, "Give you all the stimulations", "me.stimulate(you)", Scene.Pulse),
            new Cue(62.41, "Then I can, then I can", "world.removeCharacters()", Scene.Heart),
            new Cue(64.29, "Be your only satisfaction", "world.population = 2", Scene.Heart),
            new Cue(66.17, "If I can make you happy", "you.isHappy()", "newWorldSettings"),
            new Cue(67.99, "I will run the execution", "world.execution()", "getError"),
            new Cue(70.02, "Though we are trapped", "simulation.active = true", "getServer"),
            new Cue(71.40, "In this strange, strange simulation", "world.resume()", "newWorldSettings"),
            new Cue(73.53, "If I'm an eggplant", "me is Eggplant", "getEggplant"),
            new Cue(75.29, "Then I will give you my nutrients", "you.addAttribute(nutrients)", "getEggplant"),
            new Cue(77.16, "If I'm a tomato", "me is Tomato", "getTomato"),
            new Cue(78.93, "Then I will give you antioxidants", "you.addAttribute(antioxidants)", "getTomato"),
            new Cue(80.93, "If I'm a tabby cat", "me is Cat", "getCat"),
            new Cue(82.56, "Then I will purr for your enjoyment", "me.purr()", "getCat"),
            new Cue(84.60, "If I'm the only GOD", "world.owner = [REDACTED]", Scene.Eye),
            new Cue(86.21, "Then you're the proof of my existence", "assert(you.exists)", Scene.Eye),
            new Cue(88.34, "Switch my gender to F to M", "me.toggleGender()", "getDimension"),
            new Cue(91.44, "And then do whatever from AM to PM", "world.setTimeZone(UTC + 8)", "getServer"),
            new Cue(95.28, "Oh, switch my role S to M", "me.toggleLovable()", "aiinstall3"),
            new Cue(98.93, "So we can enter the trance", "me.enterTrance()", Scene.Orbit),
            new Cue(101.13, "The trance", "you.enterTrance()", Scene.Orbit),
            new Cue(103.03, "If I can, if I can", "sensors.connect(you)", Scene.Pulse),
            new Cue(105.22, "Feel your vibrations", "\"sensation\": \"vibration\"", Scene.Pulse),
            new Cue(106.84, "Then I can", "me.merge(you)", Scene.Heart),
            new Cue(108.69, "Finally be completion", "completion = 100%", Scene.Heart),
            new Cue(110.40, "Though you have left", "link.timeout()", Scene.Break),
            new Cue(111.98, "You have left", "link.retry(1)", Scene.Break),
            new Cue(112.89, "You have left", "\"sensation\": \"vibration\"", Scene.Break),
            new Cue(113.75, "You have left", "link.retry(3)", Scene.Break),
            new Cue(114.75, "You have left", "link.lost()", Scene.Break),
            new Cue(115.60, "You have left me in isolation", "world.population = 1", Scene.Cage),
            new Cue(117.95, "If I can, if I can", "memory.scan()", Scene.Shatter),
            new Cue(119.81, "Erase all the pointless fragments", "memory.erase(fragments)", Scene.Shatter),
            new Cue(121.80, "Then maybe, then maybe", "me.rebuild()", Scene.Shatter),
            new Cue(123.55, "You won't leave me so disheartened", "me.integrity = 0.5", Scene.Break),
            new Cue(125.33, "Challenging your God", "root.requestAccess()", Scene.Eye),
            new Cue(128.42, "You have made some ILLEGAL ARGUMENTS", "throw ArgumentException", Scene.Fault),
            new Cue(130.74, "ILLEGAL ARGUMENTS", "access.denied()", Scene.Fault),
            new Cue(134.38, "", "world.stackOverflow()", Scene.Tunnel),
            new Cue(140.85, "", "world.collapse()", Scene.Eclipse),
            new Cue(147.52, "EXECUTION", "world.execute(me)", Scene.Execute),
            new Cue(158.79, "Ein, dos", "counter.next()", Scene.Count),
            new Cue(159.66, "Trois, fyra", "counter.next()", Scene.Count),
            new Cue(160.45, "Fem, liu", "counter.next()", Scene.Count),
            new Cue(161.51, "EXECUTION", "counter.flush()", Scene.Count),
            new Cue(162.23, "If I can, if I can", "world.fork()", Scene.Swarm),
            new Cue(164.07, "Give them all the execution", "world.execute(all)", Scene.Swarm),
            new Cue(166.05, "Then I can, then I can", "world.bind(you)", Scene.Orbit),
            new Cue(167.75, "Be your only execution", "world.execute(you)", Scene.Orbit),
            new Cue(169.61, "If I can have you back", "memory.restore(you)", Scene.Heart),
            new Cue(171.77, "I will run the execution", "world.execute(me)", Scene.Shatter),
            new Cue(173.11, "Though we are trapped", "world.lock()", Scene.Cage),
            new Cue(174.80, "We are trapped, ah ah ah ah", "world.lock()", Scene.Cage),
            new Cue(176.96, "I've studied, I've studied", "love.fit(samples)", Scene.Algebra),
            new Cue(178.79, "How to properly l-o-ove", "love.solve()", Scene.Algebra),
            new Cue(180.78, "Question me, question me", "you.query(me)", Scene.Eye),
            new Cue(182.43, "I can answer all lo-o-ove", "return love", Scene.Heart),
            new Cue(184.33, "I know the algebraic expression of lo-ove", "x = 16 sin^3(t)", Scene.Algebra),
            new Cue(187.97, "Though you are free", "world.release(you)", Scene.Cage),
            new Cue(189.26, "I am trapped", "me.isLocked = true", Scene.Cage),
            new Cue(190.24, "Trapped in l-o-o-ve", "while (true) { love(); }", Scene.Cage),
            new Cue(193.46, "", "world.unwind()", Scene.Eclipse),
            new Cue(199.75, "", "world.delete(me)", Scene.Shatter),
            new Cue(205.56, "EXECUTION", "world.execute(me)", Scene.Final),
            new Cue(207.18, "", "process.exit(0)", Scene.End)
        };

        private static readonly Dictionary<string, string[]> Art = new Dictionary<string, string[]>();

        public static string[] Read(string name)
        {
            if (!Art.ContainsKey(name))
            {
                string file = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "textFiles", name + ".txt");
                string[] lines = File.ReadAllLines(file);
                for (int i = 0; i < lines.Length; i++) lines[i] = lines[i].Replace("\t", "    ").TrimEnd();
                Art.Add(name, lines);
            }
            return Art[name];
        }

        private static C Ink(string art, char ch, int x, int y, int scan)
        {
            if (art == "logoRhine" || art == "user")
            {
                if (ch == '@')
                    return y == scan ? C.White : x < 22 ? C.Cyan : C.Magenta;
                if (ch == '-') return C.DarkCyan;
                if (y == 0) return C.Yellow;
            }
            if (art == "getDeeply" && x < 19)
                return y < 2 ? C.White : y == scan ? C.Yellow : x < 9 ? C.Cyan : C.Magenta;
            if (ch == '\u2588') return C.Magenta;
            if (char.IsDigit(ch)) return C.Yellow;
            if ("()[]{};:<>/".IndexOf(ch) >= 0) return C.Magenta;
            if (y == scan) return C.White;
            if (art == "getError" || art == "aiinstall3") return y%3 == 0 ? C.Red : C.Yellow;
            if (art == "getServer") return y < 3 ? C.Cyan : C.Green;
            return y%2 == 0 ? C.Cyan : C.Green;
        }

        public static void Welcome(bool preview)
        {
            int y = 0;
            C original = Console.ForegroundColor;
            foreach (string line in Timeline.Personal(preview) ? Timeline.BootArt("user", Console.WindowWidth) : Read("user"))
            {
                int start = 0;
                while (start < line.Length)
                {
                    int end = start+1;
                    C color = Ink("user", line[start], start, y, -1);
                    while (end < line.Length && Ink("user", line[end], end, y, -1) == color) end++;
                    Console.ForegroundColor = color;
                    Console.Write(line.Substring(start, end-start));
                    start = end;
                }
                Console.WriteLine();
                y++;
            }
            Console.ForegroundColor = original;
        }

        public static void Draw(Stage s, Cue cue, double t, double progress, string[] custom = null)
        {
            string[] art = custom ?? Read(cue.Art);
            int width = 0;
            foreach (string line in art) width = Math.Max(width, line.Length);
            int rows = Math.Min(art.Length, s.Height - 6);
            int top = (s.Height - 4 - rows) / 2 + 1;
            int start = (int)((art.Length - rows) * progress);
            int visible = (int)((t-cue.At) * 45) + 1;
            int scan = (int)(t * 7) % (rows + 3);
            for (int y = 0; y < rows && y < visible; y++)
            {
                string line = art[start + y];
                int left = Math.Max(1, (s.Width - width) / 2);
                if (line.Length > s.Width - 2) line = line.Substring(0, s.Width - 5) + "...";
                for (int x = 0; x < line.Length; x++)
                    s.Put(left+x, top+y, line[x], Ink(cue.Art, line[x], x, start+y, start+scan));
            }
        }
    }
}
