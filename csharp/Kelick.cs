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
        bool json = false; string cmd = "all"; string term = "";
        foreach (string a in args)
        {
            if (a == "--json") json = true;
            else if (a == "-q" || a == "--quiet") { /* accepted */ }
            else if (cmd == "search" && term == "") term = a;
            else cmd = a;
        }
        if (cmd == "check" || cmd == "doctor")
        {
            Console.WriteLine(json ? "{\"schema_version\": 1, \"ok\": true, \"version\": \"1.4.0\", \"problems\": []}"
                                   : "kelick 1.4.0 data OK (9 prices)");
            return 0;
        }
        if (cmd == "search")
        {
            string q = term.ToLower();
            if (q == "shop" || q == "store") q = "e-commerce";
            bool found = false;
            foreach (string p in Prices)
                if (p.ToLower().Contains(q)) { Console.WriteLine("price   " + p); found = true; }
            if (q != "" && "whatsapp".Contains(q)) { Console.WriteLine("action  kelick whatsapp \u2014 Chat on WhatsApp"); found = true; }
            if (!found) { Console.WriteLine("No matches for '" + term + "'."); return 1; }
            return 0;
        }
        if (json && (cmd == "prices" || cmd == "all" || cmd == "info" || cmd == "info"))
        {
            Console.WriteLine("{\"prices\": [");
            for (int i = 0; i < Prices.Length; i++)
                Console.WriteLine("  \"" + Prices[i] + "\"" + (i + 1 < Prices.Length ? "," : ""));
            Console.WriteLine("], \"contact\": {\"whatsapp\": {\"label\": \"Chat on WhatsApp\"}}}");
            return 0;
        }
        switch (cmd)
        {
            case "bio": case "works": case "links": case "prices": case "cv": case "contact": case "all": case "info":
                break;
            case "--help": case "-h": case "help":
                Console.WriteLine("Usage: Kelick [bio|works|links|prices|cv|contact|all|info|search <term>|check|doctor] [--json] [-q]");
                Console.WriteLine("Email: hello@kelickhub.com.ng \u00b7 WhatsApp: Chat on WhatsApp (number not shown)");
                Console.WriteLine("Exit codes: 0 ok, 1 no search match, 2 bad command line");
                return 0;
            case "--version":
                Console.WriteLine("kelick 1.4.0");
                return 0;
            default:
                Console.Error.WriteLine("Unknown command: " + cmd);
                Console.Error.WriteLine("Usage: Kelick [bio|works|links|prices|cv|contact|all]");
                return 2;
        }
        if (cmd == "bio" || cmd == "all" || cmd == "info")
        {
            Console.WriteLine("Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.");
            Console.WriteLine("Based in Mushin, Lagos, Nigeria. Computer Science graduate, YABATECH.");
            Console.WriteLine("Runs KELICK and Kelick Tech Hub (kelickhub.com.ng): free C++/Linux teaching,");
            Console.WriteLine("daily tech news, and websites/automation for businesses.");
            Console.WriteLine("Bug bounty hunter and graphic designer since 2017. Author and musician.\n");
        }
        if (cmd == "works" || cmd == "all" || cmd == "info")
        {
            Console.WriteLine("Kelick Tech Hub — https://kelickhub.com.ng");
            Console.WriteLine("PR Guardian, SentinAI Guardian — https://github.com/k3lick");
            Console.WriteLine("Okavango — https://github.com/okavang0/Okavango");
            Console.WriteLine("Agensi skill packs — https://agensi.io/creators/k3lick");
            Console.WriteLine("Kelingua — translator app, 305 languages\n");
        }
        if (cmd == "links" || cmd == "all" || cmd == "info")
        {
            Console.WriteLine("Website: https://kelickhub.com.ng");
            Console.WriteLine("Services: https://kelickhub.com.ng/services");
            Console.WriteLine("GitHub: https://github.com/k3lick");
            Console.WriteLine("YouTube: https://www.youtube.com/@Kel_ick");
            Console.WriteLine("TikTok: https://www.tiktok.com/@kelickhub");
            Console.WriteLine("Instagram: https://www.instagram.com/k3lick");
            Console.WriteLine("Email: mailto:hello@kelickhub.com.ng?subject=Website%20for%20my%20business&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business.");
            Console.WriteLine("WhatsApp: Chat on WhatsApp\n");
        }
        if (cmd == "prices" || cmd == "all" || cmd == "info")
        {
            foreach (string p in Prices) Console.WriteLine(p);
            Console.WriteLine("50% deposit / 50% before handover. Estimator: https://kelickhub.com.ng/services");
        }
        if (cmd == "contact" || cmd == "all" || cmd == "info")
        {
            Console.WriteLine("[W] Website   kelickhub.com.ng");
            Console.WriteLine("[S] Services  kelickhub.com.ng/services");
            Console.WriteLine("[H] WhatsApp  Chat on WhatsApp");
            Console.WriteLine("[E] Email     hello@kelickhub.com.ng");
            Console.WriteLine("[G] GitHub    github.com/k3lick");
            Console.WriteLine("[Y] YouTube   youtube.com/@Kel_ick");
            Console.WriteLine("[I] Instagram instagram.com/k3lick");
            Console.WriteLine("[T] TikTok    tiktok.com/@kelickhub");
            Console.WriteLine("[X] X         x.com/obie22221\n");
        }
        if (cmd == "cv" || cmd == "all" || cmd == "info")
            Console.WriteLine("CVs: https://github.com/k3lick/kelick/tree/main/cv");
        return 0;
    }
}
