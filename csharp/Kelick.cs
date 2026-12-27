// Kelick — Obi Emeka profile, C# edition.
// Build: dotnet new console -o kelick-cs && cp Kelick.cs kelick-cs/Program.cs && dotnet run --project kelick-cs
using System;

class Kelick
{
    static void Main(string[] args)
    {
        string cmd = args.Length > 0 ? args[0] : "all";
        if (cmd == "bio" || cmd == "all")
        {
            Console.WriteLine("Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.");
            Console.WriteLine("Mushin, Lagos, Nigeria. Computer Science, YABATECH.");
            Console.WriteLine("KELICK + Kelick Tech Hub: https://kelickhub.com.ng\n");
        }
        if (cmd == "works" || cmd == "all")
        {
            Console.WriteLine("Works: Kelick Tech Hub, PR Guardian, SentinAI Guardian,");
            Console.WriteLine("Okavango (Nigeria team), Agensi skill packs, Kelingua.\n");
        }
        if (cmd == "links" || cmd == "all")
        {
            Console.WriteLine("GitHub: https://github.com/k3lick/kelick");
            Console.WriteLine("YouTube: https://www.youtube.com/@Kel_ick");
            Console.WriteLine("Email: 01kelick@gmail.com  WhatsApp: 0806 604 8530\n");
        }
        if (cmd == "prices" || cmd == "all")
            Console.WriteLine("Services from \u20A675,000. Estimator: https://kelickhub.com.ng/services");
    }
}
