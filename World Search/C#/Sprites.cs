using System;
using System.Collections.Generic;
using C = System.ConsoleColor;

namespace WorldSearch
{
    internal static class Sprites
    {
        // Every row has a fixed cell pitch. Smaller terminals keep the whole silhouette.
        static readonly Dictionary<string,string[]> Frames = new Dictionary<string,string[]> {
            {"table", new[] {
                @"           (  )   (", @"            )  (  )", @"           (    )",
                @"        .-----------.", @"        |~~~~~~~~~~~|--.", @"        |    <3     |  |",
                @"         \         /--'", @"       ---'-------'---", @"   __________________________",
                @"  /_________________________/|", @"  |=========================|/",
                @"    ||                   ||", @"    ||                   ||",
                @"    ||                   ||", @"   _||_                 _||_"}},
            {"eggplant", new[] {
                @"                     //", @"                 ___//", @"              __/WWWW\__",
                @"             /WWW%%WWW%W>", @"            +@##%WW%%%%+", @"           +#@@#%%%%%%+",
                @"         +##@##%%%%%%+", @"      ++##@@#%%%%%%:+", @"    ++##@@##%%%%%%:+",
                @"   +##@@##%%%%%%%::+", @"  +#@@##%%%%%%%:::+", @"  +###%%%%%%%::::+",
                @"  +#%%%%%%:::::++", @"   ++%:::::++++", @"     ++++++"}},
            {"cat", new[] {
                @"   /\               /\", @"  /::\_____________/::\", @" /::::\####***####/::::\",
                @" |#####*###***###*#####|", @" |###( O )#####( O )###|", @"--+##@@@@@@^@@@@@@##+--",
                @" --##@@@@@\_/@@@@@##--", @"   \###@@@@@@@@@###/", @"    /###@@@@@@@###\",
                @"   /===##@@@@@##===\", @"  /====###@@@###====\", @"  |###|###@@@###|###|",
                @"  |###|###| |###|###|", @"  (___(___)_(___)___)"}},
            {"steak", new[] {
                @"    (     (       (", @"     )     )    )  )", @"    (    _(____(__(__",
                @"      .-'##%###%##%##'-.", @"    .'--/T\##/T\##/T\##';",
                @"   /##/T\##%###%###/T\##;|", @"  |#%###%###%###%######/;|",
                @"  |'---..#########..--';;|", @"  |;;;;;;'--------';;;;;/",
                @"  :\__________________.'  :", @" /_________________________\",
                @" \_________________________/"}},
            {"human", new[] {
                @"       ,%%%%%((%_,", @"     _/%%%%%%%\%%)", @"     (%%%____%%\%",
                @"     (%.  ^   ^  )", @"      /|  O   O |\", @"      \|    ^   |/",
                @"       :  \___/ :", @"        '.___.'", @"      ___/   \___",
                @"  _  /####### #####\  _", @" (_)/#### <3 ######\(_)",
                @" / /_\############/_\ \", @" \__/|############|\__/",
                @"     |############|"}},
            {"dog", new[] {
                @"       __________", @"  ____/##########\____", @" /%%%%%###@##@###%%%%%\",
                @"|%%%%%############%%%%%|", @"|%%%%( O )####( O )%%%%|", @"|%%%|###@@@@@@@####|%%%|",
                @" \__|##@@(###)@@###|__/", @"    \##@@@\_/@@@##/", @"     '.___/U\___.'",
                @"      /===<3====\", @"     /###@@@@####\", @"    |###|@@@@|####|",
                @"    |###|#@@#|####|", @"    (___)----(___.)"}},
            {"tomato", new[] {
                @"          //", @"     \  _//   /", @"      WWWWWWWW",
                @"   ++WWWWWWWW++++", @" ++###WW#WW##WW%%%++", @"+##@@###%%%%%%%:::::+",
                @"+#@@###%%%%%%%%%::::+", @"+#@###%%%%%%%%%%::::+", @"+####%%%%%%%%%%%::::+",
                @" +##%%%%%%%%%%%::::+", @"  +#%%%%%%%%%%::::+", @"   ++%%%%%::::::++", @"     +++++++++++"}}
        };

        static readonly Dictionary<string,string[]> Mini = new Dictionary<string,string[]> {
            {"table",new[]{@"   ( )", @"  |~~~|o", @"   \_/",@"==========",@" ||    ||",@" ||    ||"}},
            {"eggplant",new[]{@"         //",@"       _WWW>",@"      +#%%+",@"   ++#@%%+",@"  +#@@%:+",@"   +++++"}},
            {"cat",new[]{@" /\     /\",@"/  \___/  \",@"| O  ^  O |",@"|    w    |",@" \  =|=  /",@"  '-._.-'"}},
            {"dog",new[]{@"  _______",@"/%#######%\",@"%% O # O %%",@" %##(o)##% ",@"  \__U__/",@"   ==<3="}},
            {"steak",new[]{@"  (  (  )",@"  _)_ )(_",@" /#T#T###\",@"|##%#%#%#|",@" \_______/",@"----------"}},
            {"human",new[]{@"  ,%%%%%,",@" ( O   O )",@"  \  v  /",@"  _'---'_",@" /##<3###\",@"  |#####|"}},
            {"tomato",new[]{@"    \ | /",@"  ++WWWWW++",@" +##@@%%%%%+",@" +#@%%%%%::+",@"  +#%%%%::+",@"   +++++"}}
        };

        static C Pigment(string key,char ch,int j)
        {
            if(ch=='<' || ch=='3' || ch=='U') return C.Red;
            if(ch=='O') return C.Cyan;
            if(ch=='@') return C.White;
            if(ch=='W') return C.Green;
            if(key=="eggplant") return j<3 ? C.Green : ch=='#' ? C.Magenta : ch=='%' ? C.DarkMagenta : C.Blue;
            if(key=="tomato") return j<2 ? C.Green : ch=='%' ? C.Red : ch==':' ? C.DarkRed : ch=='#' ? C.Yellow : C.Magenta;
            if(key=="cat") return ch=='#' ? C.Blue : ch==':' ? C.Magenta : ch=='*' ? C.DarkCyan : C.White;
            if(key=="dog") return ch=='#' ? C.Yellow : ch=='%' ? C.DarkYellow : C.White;
            if(key=="steak") return j<2 ? C.Gray : ch=='#' ? C.DarkYellow : ch=='T' ? C.Yellow : ch=='%' || ch==';' ? C.Red : C.White;
            if(key=="human") return ch=='#' ? C.Cyan : ch=='%' ? C.Magenta : C.Yellow;
            return j<3 ? C.Gray : ch=='~' ? C.Yellow : ch=='=' ? C.Magenta : j<8 ? C.Cyan : C.DarkYellow;
        }

        public static void Draw(Stage s,string key,double t,double progress,double level)
        {
            int h=s.Height-5,w=s.Width;
            for(int k=0;k<w*h/49;k++)
            {
                int x=(k*173+(int)(t*(k%5+1)))%w,y=1+(k*23+k/3)%h;
                s.Put(x,y,Math.Cos(k+t*3)>.91 ? '+' : '.',k%3==0 ? C.DarkCyan : C.DarkMagenta);
            }
            string[] rows=Frames[key];
            if(h<rows.Length+1) rows=Mini[key];
            int width=0;
            foreach(string line in rows) width=Math.Max(width,line.Length);
            int cx=w/2,top=1+(h-rows.Length)/2;
            if(h>=rows.Length+3) top+=(int)Math.Round(Math.Sin(t*3)*level);
            int left=cx-width/2;
            bool animal=key=="cat" || key=="dog";
            if(animal)
                for(int i=0;i<10;i++)
                {
                    int x=left+width-4+i;
                    int y=top+rows.Length-2-(int)Math.Round(i*.25*(1+Math.Sin(t*(key=="dog"?9:4))));
                    s.Put(x,y,'~',i%2==0 ? C.Yellow : C.Cyan);
                }
            for(int j=0;j<rows.Length;j++)
            {
                int shift=(key=="table" || key=="steak") && j<2 ? (int)Math.Round(Math.Sin(t*4+j)*2) : 0;
                if((key=="tomato" || key=="eggplant") && j<2) shift=(int)Math.Round(Math.Cos(t*5));
                for(int i=0;i<rows[j].Length;i++)
                {
                    char ch=rows[j][i];
                    if(ch==' ') continue;
                    if(animal && ch=='O' && Math.Sin(t*4.1)>.91) ch='-';
                    if(key=="dog" && ch=='U' && Math.Sin(t*8)<0) ch='v';
                    if(key=="eggplant" && progress>.51 && ch=='%' && (i+j)%5==0) ch='/';
                    int y=top+j;
                    if(key=="table" && h>=rows.Length+3) y+=(int)Math.Round((i-width*.5)*Math.Sin(t*4)*.071);
                    if(y>0 && y<=h) s.Put(left+i+shift,y,ch,Pigment(key,ch,j));
                }
            }
            int spread=Math.Min(w/2-3,width/2+6);
            for(int i=0;i<6;i++)
            {
                int x=cx+(i%2==0 ? -spread : spread)+(int)Math.Round(2*Math.Sin(t*3+i));
                int y=1+(int)((i*5+t*4)%h);
                s.Text(x-1,y,i%3==0 ? "<3" : ".*",i%2==0 ? C.Cyan : C.Magenta);
            }
        }
    }
}
