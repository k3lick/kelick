// Kelick — Obi Emeka profile, C# edition. Data mirrors python/kelick/data.py
// (single source of truth — keep in sync; tests/test_backend.py checks parity).
// Build: dotnet new console -o kelick-cs && cp Kelick.cs kelick-cs/Program.cs && dotnet run --project kelick-cs
using System;

class Kelick
{
    static readonly string[] Prices = {
        "Starter website ₦75,000", "Business website ₦150,000",
        "Catalogue / blog ₦180,000", "School / clinic ₦200,000",
        "Booking site ₦250,000", "E-commerce ₦300,000",
        "Custom build ₦500,000", "Automation ₦50,000", "Linux support ₦25,000"
    };
    static int Main(string[] args)
    {
        string cmd = args.Length > 0 ? args[0] : "all";
        switch (cmd)
        {
            case "bio": case "works": case "links": case "prices": case "cv": case "all":
                break;
            case "--help": case "-h":
                Console.WriteLine("Usage: Kelick [bio|works|links|prices|cv|all]");
                return 0;
            default:
                Console.Error.WriteLine("Unknown command: " + cmd);
                Console.Error.WriteLine("Usage: Kelick [bio|works|links|prices|cv|all]");
                return 2;
        }
        if (cmd == "bio" || cmd == "all")
        {
            Console.WriteLine("Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.");
            Console.WriteLine("Based in Mushin, Lagos, Nigeria. Computer Science graduate, YABATECH.");
            Console.WriteLine("Runs KELICK and Kelick Tech Hub (kelickhub.com.ng): free C++/Linux teaching,");
            Console.WriteLine("daily tech news, and websites/automation for businesses.");
            Console.WriteLine("Bug bounty hunter and graphic designer since 2017. Author and musician.\n");
        }
        if (cmd == "works" || cmd == "all")
        {
            Console.WriteLine("Kelick Tech Hub — https://kelickhub.com.ng");
            Console.WriteLine("PR Guardian, SentinAI Guardian — https://github.com/k3lick");
            Console.WriteLine("Okavango — https://github.com/okavang0/Okavango");
            Console.WriteLine("Agensi skill packs — https://agensi.io/creators/k3lick");
            Console.WriteLine("Kelingua — translator app, 305 languages\n");
        }
        if (cmd == "links" || cmd == "all")
        {
            Console.WriteLine("Website: https://kelickhub.com.ng");
            Console.WriteLine("Services: https://kelickhub.com.ng/services");
            Console.WriteLine("GitHub: https://github.com/k3lick");
            Console.WriteLine("YouTube: https://www.youtube.com/@Kel_ick");
            Console.WriteLine("TikTok: https://www.tiktok.com/@kelickhub");
            Console.WriteLine("Instagram: https://www.instagram.com/k3lick");
            Console.WriteLine("Email: mailto:obie22221@gmail.com?subject=Website%20for%20my%20business&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business.");
            Console.WriteLine("WhatsApp: https://wa.me/2348066048530?text=Hello%20Kelick%2C%20I%20need%20a%20website%20for%20my%20business.\n");
        }
        if (cmd == "prices" || cmd == "all")
        {
            foreach (string p in Prices) Console.WriteLine(p);
            Console.WriteLine("50% deposit / 50% before handover. Estimator: https://kelickhub.com.ng/services");
        }
        if (cmd == "cv" || cmd == "all")
            Console.WriteLine("CVs: https://github.com/k3lick/kelick/tree/main/cv");
        return 0;
    }
}
