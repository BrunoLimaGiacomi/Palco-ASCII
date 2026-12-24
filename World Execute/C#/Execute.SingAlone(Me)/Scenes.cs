using System;
using C = System.ConsoleColor;

namespace Execute.SingAlone_Me_
{
    internal enum Scene
    {
        Archive, Pulse, Heart, Orbit, Break, Cage, Shatter, Eye, Fault, Tunnel,
        Eclipse, Execute, Count, Swarm, Algebra, Final, End
    }

    internal static class Scenes
    {
        private const double Tau = Math.PI * 2;
        private static readonly double[] Hits = { 147.52, 148.59, 149.78, 150.64, 151.53, 152.43,
            153.32, 154.31, 155.20, 156.18, 157.12, 158.02 };

        public static int Strike(double t)
        {
            int n = 0;
            while (n + 1 < Hits.Length && t >= Hits[n + 1]) n++;
            return n;
        }

        // Stable particle seeds. No state is shared between consecutive frames.
        private static double Noise(int seed)
        {
            double n = Math.Sin(seed * 75.317 + 9.13) * 43758.54;
            return n - Math.Floor(n);
        }

        internal static void Stars(Stage s, double t)
        {
            for (int i = 0; i < s.Width * s.Height / 32; i++)
            {
                double d = Noise(i+310);
                int x = (int)((Noise(i) * s.Width + t * (1 + d * 5)) % s.Width);
                int y = 1 + (int)(Noise(i+510) * (s.Height - 5));
                bool flare = Math.Sin(i + t * 3) > .965;
                s.Put(x, y, flare ? '+' : d < .45 ? '.' : '\'', flare ? (i%2 == 0 ? C.Yellow : C.White)
                    : i%5==0 ? C.DarkMagenta : i%3==0 ? C.DarkCyan : C.DarkGray);
            }
        }

        public static void Draw(Stage s, Scene scene, double t, double age, double p, double level)
        {
            Stars(s, t);
            if (scene != Scene.End)
            {
                int bars = (int)((s.Height-6)*.48*level);
                for (int j = -bars; j <= bars; j++)
                {
                    C color = Math.Abs(j) >= bars-1 ? C.White : Math.Abs(j) > bars*.62 ? C.Magenta : C.DarkCyan;
                    s.Put(0, s.MidY+j, '=', color);
                    s.Put(s.Width-1, s.MidY+j, '=', color);
                }
            }
            switch (scene)
            {
                case Scene.Pulse: Waves(s, t, .7 + .5*level); break;
                case Scene.Orbit: Orbit(s, t); break;
                case Scene.Heart:
                    Waves(s, t, .45);
                    Heart(s, t, 0, 0, 1, false);
                    break;
                case Scene.Break:
                    double gap = 2 + 12*p;
                    Waves(s, t, (.6+.45*level)*(1-p*.65));
                    Heart(s, t, gap, .09*p, 1, false);
                    s.Label(-16-gap, 0, " ME ", C.Cyan);
                    s.Label(16+gap, 0, p < .8 ? " YOU " : " --- ", C.Yellow);
                    break;
                case Scene.Cage: Cage(s, t, p); break;
                case Scene.Shatter:
                    bool restore = t < 125;
                    double amount = restore ? Math.Pow(Math.Sin(Math.PI*p*.90), 2) : p;
                    Heart(s, t, 0, amount, 1, false);
                    break;
                case Scene.Eye: Eye(s, t, false); break;
                case Scene.Fault: Eye(s, t, true); break;
                case Scene.Tunnel: Tunnel(s, age); break;
                case Scene.Eclipse: Eclipse(s, age, p, level); break;
                case Scene.Execute:
                    int n = Strike(t);
                    Burst(s, t-Hits[n], n);
                    break;
                case Scene.Count:
                    int count = Math.Min(7, 1 + (int)(age / .435));
                    Burst(s, age % .435, count);
                    s.Label(0, 0, count == 7 ? " [ EXECUTE ] " : " [ 0" + count + " ] ", C.White);
                    break;
                case Scene.Swarm: Swarm(s, age, p); break;
                case Scene.Algebra:
                    s.Line(-34, 0, 34, 0, '-', C.DarkCyan);
                    s.Line(0, -9, 0, 9, '|', C.DarkCyan);
                    for (int i = -30; i <= 30; i += 5) s.Dot(i, 0, '+', C.Cyan);
                    Heart(s, t, 0, 0, Math.Min(1, p*1.3), true);
                    s.Label(28, -6, "f(t)", C.Cyan);
                    s.Label(-28, 5, "dy/dx", C.Cyan);
                    break;
                case Scene.Final: Burst(s, age, 12); break;
                case Scene.End:
                    for (int i = 0; i < 100; i++)
                    {
                        double a = i * 2.4;
                        double r = Math.Sqrt(i) * Math.Max(.03, 1-age*.36);
                        s.Dot(2*r*Math.Cos(a+age), r*Math.Sin(a+age), '.', C.DarkCyan);
                    }
                    s.Label(0, 0, (int)(age*2)%2 == 0 ? " > _ " : " >   ", C.White);
                    break;
            }
        }

        private static void Waves(Stage s, double t, double strength)
        {
            for (int band = -2; band <= 2; band++)
            {
                double last = 0;
                for (int i = -160; i <= 160; i++)
                {
                    double x = i * .25;
                    double y = strength * (1 + 6*Math.Cos(x*.039)) * Math.Sin(x*.26 - t*7 + .53*band)
                        * Math.Cos(x*.09+t*2) + band*.75;
                    C ink = band == 0 ? C.White : band < 0 ? C.Cyan : C.Magenta;
                    if (i > -160) s.Line(x-.25, last, x, y, band == 0 ? '#' : '~', ink);
                    last = y;
                }
            }
        }

        private static void Orbit(Stage s, double t)
        {
            for (int k = 0; k < 3; k++)
            {
                for (int i = 0; i < 270; i++)
                {
                    double a = t*1.8 - Tau*i/270 + k*Math.PI;
                    double x = 30*Math.Cos(a);
                    double y = 7*Math.Sin(2*a + Math.Sin(t)*.4) + (k-1)*1.35;
                    s.Dot(x, y, i < 6 ? '@' : i < 38 ? '=' : '.', i < 6 ? C.White : k == 1 ? C.Cyan : C.Magenta);
                }
            }
            s.Label(0, 0, " [ oo ] ", C.White);
        }

        // The same parametric heart becomes a graph, a torn signal and a cloud of debris.
        private static void Heart(Stage s, double t, double gap, double scatter, double trace, bool graph)
        {
            double beat = graph ? 1 : .92 + .1*Math.Pow(Math.Cos(t*6.8), 6);
            for (int layer = graph ? 0 : 6; layer >= 0; layer--)
            {
                double size = beat * (1 - layer*.115);
                for (int i = 0; i <= 260*trace; i++)
                {
                    double a = Tau*i/260;
                    double x = 19*Math.Pow(Math.Sin(a), 3)*size;
                    double y = -(13*Math.Cos(a)-5*Math.Cos(2*a)-2*Math.Cos(3*a)-Math.Cos(4*a)+2)*.52*size;
                    int seed = i/3 + layer*100;
                    double side = x < Math.Sin(y*2)*1.6 ? -1 : 1;
                    x += side * gap + scatter * (Noise(seed)-.5)*86;
                    y += scatter * (Noise(seed+11)-.5)*35 + side * gap * .09;
                    C ink = layer == 0 ? C.White : layer < 3 ? C.Magenta : C.DarkRed;
                    if (gap > 0 && side < 0) ink = layer == 0 ? C.White : C.Cyan;
                    char c = layer == 0 ? '#' : layer < 3 ? '+' : '.';
                    if (scatter > .3) c = "01:*"[seed%4];
                    s.Dot(x, y, c, ink);
                    if (graph && i+1 > 260*trace) s.Label(x, y, "(@)", C.Yellow);
                }
            }
        }

        private static void Cage(Stage s, double t, double p)
        {
            double angle = t*.85;
            for (int i = 0; i < 16; i++)
            {
                double a = angle + i*Tau/16;
                double x = 15*Math.Cos(a), y = 2.9*Math.Sin(a);
                C ink = y > 0 ? (x > 0 ? C.Magenta : C.Cyan) : (x > 0 ? C.DarkMagenta : C.DarkCyan);
                s.Line(x, y-6, x, y+6, '|', ink);
                double u = 15*Math.Cos(a+Tau/16), v = 2.9*Math.Sin(a+Tau/16);
                s.Line(x, y-6, u, v-6, '=', ink);
                s.Line(x, y+6, u, v+6, '=', ink);
            }
            s.Label(0, -1, " (o) ", C.White);
            s.Label(0, 0, @" /|\ ", C.White);
            s.Label(0, 1, @" / \ ", C.White);
            s.Label(0, 4, " [ ME ] ", C.Magenta);
            double flight = 18 + 15*p;
            s.Label(flight, -7*p, " YOU ", C.Yellow);
            for (int j = 1; j <= 8; j++) s.Dot(flight-j, -7*p + Math.Sin(t*5+j), '.', C.Yellow);
        }

        private static void Eye(Stage s, double t, bool fault)
        {
            double open = 1 - .88*Math.Pow(Math.Max(0, Math.Cos(t*2.5)), 22);
            double iris = Math.Sin(t*2)*7;
            for (int j = -18; j <= 18; j++)
            {
                double y = j*.5;
                double shift = fault && Noise(j+(int)(t*8)) > .68 ? 12*Math.Sin(j+t*4) : 0;
                for (int i = -35; i <= 35; i++)
                {
                    double lid = 8*open*(1 - i*i/900.0);
                    double r = Math.Sqrt((i-iris)*(i-iris)*.25 + y*y);
                    if (Math.Abs(y) > lid+.35) continue;
                    char c = Math.Abs(y) >= lid-.3 ? '#' : r < 2.7 ? ' ' : r < 5.8 ? "@=+:."[(int)(r*4+t*6)%5] : '.';
                    s.Dot(i+shift, y, c, fault ? (r < 5.8 ? C.Yellow : C.Red)
                        : r < 4 ? C.Magenta : r < 5.8 ? C.Cyan : c == '#' ? C.White : C.Blue);
                }
            }
            s.Label(iris, 0, fault ? " ! " : " * ", C.Yellow);
            if (fault)
                for (int k = 0; k < 9; k++)
                    s.Label((k%2==0 ? -1:1)*(22+9*Math.Sin(k+t)), (k*2.25+t*3)%20-10,
                        k%3==0 ? " E_ARGUMENT " : " 0x" + ((int)(t*40)+k*215).ToString("X4") + " ", C.Yellow);
        }

        private static void Tunnel(Stage s, double age)
        {
            for (int i = 0; i < 13; i++)
            {
                double z = (i/13.0 + age*.37)%1;
                double r = 1.2 + 32*z*z*z;
                double a = age*.9 + z*2.3;
                for (int k = 0; k < 4; k++)
                {
                    double b = a+k*Math.PI/2;
                    s.Line(2.2*r*Math.Cos(b), r*Math.Sin(b), -2.2*r*Math.Sin(b), r*Math.Cos(b),
                        z>.73 ? '#' : "+:."[i%3], i%3==0 ? C.Red : i%3==1 ? C.DarkMagenta : C.Yellow);
                }
            }
            s.Label(0, 0, " { ! } ", C.White);
        }

        private static void Eclipse(Stage s, double age, double p, double level)
        {
            double radius = 1.5 + level + 5*Math.Sin(p*Math.PI);
            for (int i = 0; i < 1250; i++)
            {
                double d = Noise(i);
                double r = radius + .5 + 15*d*d;
                double a = i*2.4 + age*20/r;
                double x = 2*r*Math.Cos(a);
                double y = r*Math.Sin(a)*.21 - x*.12;
                // The far edge bends behind the dark core.
                if (Math.Sin(a) < 0) y -= Math.Max(0, 1-Math.Abs(x)/(radius*2.7))*radius;
                s.Dot(x, y, d < .38 ? '=' : d < .8 ? ':' : '.', d < .25 ? C.White : d < .6 ? C.Yellow : C.Red);
            }
            for (int i = 0; i < 220; i++)
            {
                double a = Tau*i/220;
                double x = 2*radius*Math.Cos(a), y = radius*Math.Sin(a);
                s.Line(0, 0, x*.95, y*.95, ' ', C.Black);
            }
            for (int i = 0; i < 220; i++)
            {
                double a = Tau*i/220;
                s.Dot(2*radius*Math.Cos(a), radius*Math.Sin(a), i%6==0 ? '*' : '#', C.White);
            }
        }

        private static void Burst(Stage s, double age, int n)
        {
            double shock = 1 - Math.Exp(-age*5);
            for (int i = 0; i < 60; i++)
            {
                double a = i*Tau/60 + .09*n;
                double r = 2+shock*(4+14*Noise(i+n));
                double u = 2.6*Math.Cos(a), v = Math.Sin(a);
                s.Line(u*r, v*r, u*r*1.36, v*r*1.36, i%3==0 ? '#' : '.', i%3==0 ? C.Red : C.DarkRed);
            }
            for (int i = 0; i < 240; i++)
            {
                double a = Tau*i/240 + age*.3;
                s.Dot(21*Math.Cos(a), 8*Math.Sin(a), i%20==0 ? '@' : ':', i/20<=n ? C.Yellow : C.DarkRed);
            }
            double span = Math.Min(1, age*6);
            for (int j = -1; j <= 1; j++)
            {
                s.Line(-14+j, -6, -14+j+28*span, -6+12*span, '#', j==0 ? C.White : C.Red);
                s.Line(14+j, -6, 14+j-28*span, -6+12*span, '#', j==0 ? C.White : C.Red);
            }
            if (n < 12)
            {
                for (int i = 0; i <= n; i++)
                {
                    double a = i*Tau/12 - Math.PI/2;
                    s.Label(30*Math.Cos(a), 9*Math.Sin(a), "["+(i+1).ToString("00")+"]",
                        i == n ? C.White : C.DarkRed);
                }
            }
            s.Label(0, 0, " < EXECUTE > ", C.Yellow);
        }

        private static void Swarm(Stage s, double age, double p)
        {
            for (int i = 0; i < 24; i++)
            {
                double x = (i%6-2.5)*12, y = (i/6-1.5)*5;
                bool gone = i < (p-.36)*38;
                if (i > age*23) break;
                if (gone) s.Label(x, y, " -x- ", C.Red);
                else
                {
                    s.Label(x, y-1, "(o)", C.Yellow);
                    s.Label(x, y, (i+(int)(age*4))%2==0 ? @"/|\" : @"\|/", i%2 == 0 ? C.Cyan : C.Magenta);
                    s.Label(x, y+1, @"/ \", C.Cyan);
                }
            }
        }
    }
}
