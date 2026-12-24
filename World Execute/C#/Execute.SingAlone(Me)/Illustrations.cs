using System;
using System.Globalization;
using C = System.ConsoleColor;

namespace Execute.SingAlone_Me_
{
    internal static class Illustrations
    {
        private const double Tau = 2 * Math.PI;

        public static void Draw(Stage s, Cue cue, double t, double progress, double level)
        {
            switch (cue.Art)
            {
                case "generatingWorld1": Planet(s, t, progress, level, true); break;
                case "newWorldSettings": Planet(s, t, progress, level, false); break;
                case "getTangent": Sine(s, t, level); break;
                case "getDimension":
                case "getCircumference": Geometry(s, t, cue.Art == "getDimension"); break;
                case "AC2DC": Converter(s, t, level); break;
                case "getEggplant":
                case "getTomato":
                case "getCat": Sprites.Draw(s, cue.Art, t, level); break;
                default: Lyrics.Draw(s, cue, t, progress); break;
            }
        }

        // Texture a sphere in longitude/latitude so features turn around the limb.
        private static void Planet(Stage s, double t, double progress, double level, bool generating)
        {
            Scenes.Stars(s, t);
            int height = s.Height - 5;
            double r = Math.Min((height-1)*.46, s.Width/(generating ? 6.7 : 8.7));
            int cx = generating ? (int)(s.Width*(.34 + .1*progress)) : s.Width*3/10;
            int cy = (height+1)/2;
            if (generating)
            {
                int comet = (int)((t*.24%1)*(s.Width+20));
                for (int j = 0; j < 16; j++)
                    s.Put(comet-j, 1+Math.Max(0, comet-j)*height/(2*s.Width), j == 0 ? '*' : j < 6 ? '=' : '.',
                        j == 0 ? C.White : j < 6 ? C.Cyan : C.Magenta);
            }
            double spin = t*.42;
            for (int j = -(int)r; j <= r; j++)
            {
                double y = j/r;
                double lat = Math.Asin(y);
                for (int i = -(int)(2*r); i <= 2*r; i++)
                {
                    double x = i/(2*r), z2 = 1-x*x-y*y;
                    if (z2 < 0) continue;
                    double z = Math.Sqrt(z2);
                    double lon = Math.Atan2(x,z) + spin;
                    double land = Math.Sin(3*lon+2*lat) + .73*Math.Sin(lon-6*lat)
                        + .45*Math.Sin(7*lon+5*lat) + .25*Math.Cos(11*lon-13*lat);
                    double light = .7*z - .6*x - .4*y;
                    bool coast = land > .28, night = light < .15;
                    char c = coast ? land > 1 ? '#' : '%' : light > .6 ? '~' : ':';
                    C ink = coast ? (night ? C.DarkGreen : C.Green) : night ? C.DarkBlue : C.Blue;
                    if (Math.Abs(lat) > 1.03 || Math.Sin(10*lat + 2*Math.Cos(4*lon-t*.38)) > .96)
                    {
                        c = '='; ink = night ? C.DarkCyan : C.White;
                    }
                    if (night && coast && (i*11+j*7)%9 == 0) { c = '*'; ink = C.Yellow; }
                    if (z < .37) { c = '@'; ink = night ? C.Magenta : C.Cyan; }
                    s.Put(cx+i, cy+j, c, ink);
                }
            }

            // Tilted orbit, with the back arc hidden by the globe.
            for (int i = 0; i < 260; i++)
            {
                double a = Tau*i/260;
                double x = 2.85*r*Math.Cos(a), y = r*.33*Math.Sin(a) - x*.16;
                if (Math.Sin(a) < 0 && x*x*.25+y*y < r*r) continue;
                bool glint = Math.Cos(a-t*1.9) > .98;
                s.Put(cx+(int)Math.Round(x), cy+(int)Math.Round(y),
                    glint ? '*' : i%3 == 0 ? '=' : '.', glint ? C.White : i%3 == 0 ? C.Magenta : C.Yellow);
            }
            if (generating)
            {
                double orbit = Tau*progress;
                int x = (int)(s.Width*(.80+.07*Math.Cos(orbit)));
                int y = (int)(height*(.29+.13*Math.Sin(orbit)))+1;
                int radius = Math.Max(1, (int)(r*.26));
                for (int j = -radius; j <= radius; j++)
                    for (int i = -2*radius; i <= 2*radius; i++)
                    {
                        if (i*i*.25+j*j > radius*radius) continue;
                        bool crater = (i+3*j)%5 == 0;
                        s.Put(x+i, y+j, crater ? 'o' : i < 0 ? '#' : ':',
                            crater ? C.Yellow : i < 0 ? C.White : C.DarkYellow);
                    }
                int length = Math.Min(24, s.Width*3/10);
                int left = s.Width-length-2;
                int row = Math.Min(height-1, cy+(int)(r*.57));
                string phase = progress < .3 ? "OCEANS" : progress < .6 ? "CLIMATE" : progress < .85 ? "LIFE" : "ONLINE";
                s.Text(left, row, phase.PadRight(length), C.Cyan);
                for (int i = 0; i < length; i++)
                    s.Put(left+i, row+1, i < length*progress ? '#' : '-', i >= length*progress ? C.DarkGray
                        : i < progress*length-2 ? C.Magenta : level > .6 ? C.White : C.Yellow);
            }
            else
            {
                bool past = t >= 50 && t < 54.74;
                int left = s.Width*3/5, row = cy-3;
                int width = s.Width-left;
                string[] info = { past ? "BABYLON" : "ARCADIA", "---------------",
                    "World   Terra", "Life    True", "Year    " + (past ? "2332 BC" : "365 d"),
                    "People  2", "Seed    089247" };
                for (int i = 0; i < info.Length; i++)
                {
                    s.Text(left, row+i, info[i].PadRight(width), i == 0 ? C.Yellow : i == 1 ? C.Magenta : C.Cyan);
                    if (i >= 2) s.Text(left+8, row+i, info[i].Substring(8), i == 3 ? C.Green : C.White);
                }
            }
        }

        private static void Sine(Stage s, double t, double level)
        {
            int x0 = 4, length = s.Width-9, y0 = (s.Height-4)/2;
            double amp = (s.Height-7)*.34;
            double a = Tau*(t-36.77)/(40.36-36.77);
            double slope = Math.Cos(a);
            int point = (int)Math.Round(length*a/Tau);
            int last = y0;
            for (int i = 0; i <= length; i++)
            {
                double angle = Tau*i/length;
                int x = x0+i;
                if (i % Math.Max(4, length/8) == 0)
                    for (int y = 2; y < s.Height-6; y+=2) s.Put(x, y, '.', C.DarkGray);
                s.Put(x, y0, '-', C.DarkCyan);
                int tangent = (int)Math.Round(y0-amp*(Math.Sin(a)+slope*(angle-a)));
                if (tangent > 1 && tangent < s.Height-5)
                    s.Put(x, tangent, Math.Abs(i-point)<length*.12 ? '=' : '.', C.Yellow);
                double value = Math.Sin(angle);
                int curve = (int)Math.Round(y0-amp*value);
                C color = value > 0 ? C.Cyan : C.Magenta;
                if (i < point && i > point-length*.23)
                    for (int j = Math.Min(curve,y0)+1; j < Math.Max(curve,y0); j++)
                        s.Put(x, j, j%2 == 0 ? ':' : '.', value > 0 ? C.DarkCyan : C.DarkMagenta);
                for (int row = Math.Min(last,curve); row <= Math.Max(last,curve); row++)
                    s.Put(x, row, Math.Abs(i-point)<3 ? '#' : '*', color);
                last = curve;
            }
            for (int y = 2; y < s.Height-5; y++) s.Put(x0, y, '|', C.Cyan);
            string[] marks = { "0", "pi/2", "pi", "3pi/2", "2pi" };
            for (int k = 0; k <= 4; k++)
            {
                int x = x0+(int)Math.Round(length*k*.25);
                s.Put(x, y0, '+', C.White);
                s.Text(x-marks[k].Length/2, s.Height-5, marks[k], C.Gray);
            }
            s.Text(1, 1, " y = sin(x) ", C.Cyan);
            s.Text(s.Width-19, 1, " slope = " + slope.ToString("+0.00;-0.00;0.00", CultureInfo.InvariantCulture), C.Yellow);
            s.Text(x0+point-1, (int)Math.Round(y0-amp*Math.Sin(a)), level > .6 ? "(@)" : "(o)", C.White);
        }

        private static void Geometry(Stage s, double t, bool points)
        {
            Scenes.Stars(s, t);
            if (points)
            {
                // Project a rotating cube and keep corresponding vertices color-coded.
                double a = t*1.45;
                double[] x = new double[8], y = new double[8];
                for (int i = 0; i < 8; i++)
                {
                    double u = (i&1)==0 ? -1 : 1, v = (i&2)==0 ? -1 : 1;
                    x[i] = 12*(u*Math.Cos(a)-v*Math.Sin(a));
                    y[i] = 2.5*(u*Math.Sin(a)+v*Math.Cos(a))+((i&4)==0 ? -5 : 5);
                    for (int bit = 1; bit <= 4; bit *= 2)
                        if ((i&bit) != 0)
                            s.Line(x[i],y[i],x[i-bit],y[i-bit], bit==4 ? '|' : '+',
                                bit==4 ? C.Yellow : bit==1 ? C.Cyan : C.Magenta);
                }
                for (int i = 0; i < 8; i++) s.Label(x[i],y[i],"@"+i,C.White);
                s.Label(-29, 0, s.Width < 60 ? "xyz" : "[ x,y,z ]", C.Cyan);
                s.Label(29, 0, "R^3", C.Magenta);
                return;
            }
            double angle = t*2.6;
            double endX = 16*Math.Cos(angle), endY = 8*Math.Sin(angle);
            for (int i = 0; i < 200; i++)
            {
                double u = angle-Tau*i/200;
                s.Dot(16*Math.Cos(u), 8*Math.Sin(u), i%10==0 ? '+' : '#', i<100 ? C.Cyan : C.Magenta);
            }
            s.Line(0,0,endX,endY,'-',C.Yellow);
            s.Label(endX,endY,"(@)",C.White);
            s.Label(0,0,"+",C.White);
            s.Label(-29,0,"r = 5",C.Cyan);
            s.Label(31,0,"2*pi*r",C.Magenta);
        }

        private static void Converter(Stage s, double t, double level)
        {
            s.Line(-38, 0, 38, 0, '.', C.DarkGray);
            for (int i = 0; i < 180; i++)
            {
                double x = i/6.0;
                double v = Math.Sin(x*.43-7*t);
                s.Dot(-37+x, (5+level)*v, '#', v > 0 ? C.Magenta : C.Cyan);
                s.Dot(7+x, -4, (i-(int)(t*50))%24==0 ? '>' : '=', C.Green);
            }
            s.Label(-22, -9, "AC", C.Cyan);
            s.Label(22, -9, "DC", C.Green);
            if (s.Width >= 60 && s.Height >= 21)
            {
                s.Label(0,-2,"+--------+",C.Magenta);
                s.Label(0,0, "| ~ -> = |",C.Yellow);
                s.Label(0,2, "+--------+",C.Cyan);
            }
            else s.Label(0,0," -> ",C.Yellow);
        }
    }
}
