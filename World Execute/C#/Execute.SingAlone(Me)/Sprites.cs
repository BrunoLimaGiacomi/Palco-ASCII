using System;
using C = System.ConsoleColor;

namespace Execute.SingAlone_Me_
{
    internal static class Sprites
    {
        // Each glyph is both a texture and a pigment. All rows share one origin,
        // so the outline stays intact even when the terminal aspect ratio changes.
        private static readonly string[] Aubergine = {
            "                   //",
            "                __//",
            "             _/WWWW\\_",
            "            /WW%WW%WW>",
            "           +##%%#%%%+",
            "          +#@#%%%%%%+",
            "        +##@#%%%%%%+",
            "     ++##@@#%%%%%%+",
            "   ++##@@##%%%%%%+",
            "  +##@@##%%%%%%%+",
            " +##@@##%%%%%%::+",
            " +####%%%%%%:::+",
            " +#%%%%%%::::++",
            "  ++%:::::+++",
            "    ++++++"
        };
        private static readonly string[] Fruit = {
            "           //",
            "      \\  _//   /",
            "       WWWWWWWW",
            "   +++WWWWWWWW++++",
            " ++###WW#WW##WW%%%++",
            "+##@@###%%%%%%%:::::+",
            "+#@@###%%%%%%%%%::::+",
            "+#@###%%%%%%%%%%::::+",
            "+####%%%%%%%%%%%::::+",
            " +##%%%%%%%%%%%::::+",
            "  +%%%%%%%%%%:::::+",
            "   ++%%%%%::::::++",
            "     +++++++++++"
        };
        private static readonly string[] Tabby = {
            "   /\\             /\\",
            "  /::\\___________/::\\",
            " /::::###|##|##|###::::\\",
            " |#######|##|##|#######|",
            " |##@@(O)#######(O)@@##|",
            "---#@@@@@@@^@@@@@@@#---",
            " --#@@@@@@\\_/@@@@@@#--",
            "   \\###@@@@@@@@@###/",
            "    /###@@@@@@@####\\",
            "   /==###@@@@@###===\\",
            "  /====###@@@###=====\\",
            "  |###|###@@@###|####|",
            "  |###|###| |###|####|",
            "  (___(___)_(___)____)"
        };
        private static readonly string[] SmallFruit = {
            "    \\ | /", "  ++WWWWW++", " +##@@%%%%%+", " +#@%%%%%::+", "  +#%%%%::+", "   +++++++"
        };
        private static readonly string[] SmallAubergine = {
            "         //", "       _WWW>", "      +#%%+", "   ++#@%%+", "  +#@@%:+", "   +++++"
        };
        private static readonly string[] SmallTabby = {
            " /\\     /\\", "/  \\___/  \\", "| O  /|\\ O |", "|    w     |", " \\  =|=   /", "  '-.__.-'"
        };

        public static void Draw(Stage s, string art, double t, double level)
        {
            bool cat = art == "getCat", tomato = art == "getTomato";
            int height = s.Height-5;
            bool side = s.Width >= 61;
            bool small = height < (side ? 15 : 18);
            string[] body = cat ? (small ? SmallTabby : Tabby) :
                tomato ? (small ? SmallFruit : Fruit) : (small ? SmallAubergine : Aubergine);
            int center = side ? s.Width/2 - 14 : s.Width/2;
            int width = small ? 12 : cat ? 24 : 22;
            int left = center-width/2;
            int top = 1+(height-body.Length-(side ? 0 : 2))/2;
            if (!cat && height-body.Length > 4) top += (int)Math.Round(Math.Sin(t*3)*.8);
            bool blink = cat && (t%2.2 < .18);
            Scenes.Stars(s,t);

            if (cat)
            {
                int tail = left+width-3;
                for (int i = 0; i < 9; i++)
                {
                    int y = top+body.Length-1-(int)Math.Round(i*.5);
                    int x = tail+i+(int)Math.Round(i*.28*Math.Sin(3*t));
                    s.Put(x,y,'~',i%3==0 ? C.DarkYellow : C.Yellow);
                }
            }
            for (int j = 0; j < body.Length; j++)
            {
                int sway = !cat && j < 2 ? (int)Math.Round(Math.Sin(t*4)) : 0;
                for (int i = 0; i < body[j].Length; i++)
                {
                    char c = body[j][i];
                    if (c == ' ') continue;
                    C color;
                    if (cat)
                    {
                        color = c == 'O' ? C.Cyan : c == '@' || c == '-' ? C.White :
                            c == '^' || c == ':' || c == 'w' ? C.Magenta :
                            c == '|' || c == '=' ? C.DarkYellow : C.Yellow;
                        if (blink && c == 'O') c = '-';
                    }
                    else if ("W/\\_>".IndexOf(c) >= 0) color = c == 'W' ? C.Green : C.DarkGreen;
                    else if (c == '@') color = C.White;
                    else if (tomato) color = c == ':' ? C.DarkRed : c == '#' ? C.Yellow :
                        c == '+' ? C.Magenta : C.Red;
                    else color = c == ':' ? C.Blue : c == '#' ? C.Cyan :
                        c == '+' ? C.Magenta : C.DarkMagenta;
                    s.Put(left+i+sway,top+j,c,color);
                }
            }
            // A tiny two-tone heart rises away from the sprite.
            int hx = center+(small ? 10 : 15);
            int hy = top+3-(int)(t*2%4);
            s.Text(hx-2,hy,"<",C.Cyan);
            s.Text(hx-1,hy,"3",C.Magenta);
            string item = cat ? "TABBY CAT" : tomato ? "TOMATO" : "EGGPLANT";
            string stat = cat ? "Purr" : tomato ? "Antioxidants" : "Nutrients";
            C accent = cat ? C.Yellow : tomato ? C.Red : C.Magenta;
            int bars = (int)Math.Round(level*12);
            string meter = "[" + new string('#',bars) + new string('.',12-bars) + "]";
            if (side)
            {
                int x = s.Width/2+10, y = s.MidY-3;
                s.Text(x,y,item.PadRight(16),accent);
                s.Text(x,y+1,"----------------",C.DarkCyan);
                s.Text(x,y+2,cat ? "Class    Feline " : "Class    Fruit  ",C.White);
                s.Text(x,y+3,cat ? "Voice    Meow   " : "Edible   True   ",C.Green);
                s.Text(x,y+5,stat.PadRight(16),C.Cyan);
                s.Text(x,y+6,meter,accent);
            }
            else
            {
                s.Center(height-1,item,accent);
                s.Center(height,stat+"  "+meter,C.Cyan);
            }
        }
    }
}
