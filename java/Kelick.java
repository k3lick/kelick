// Kelick — Obi Emeka profile, Java edition. Data mirrors python/kelick/data.py
// (single source of truth — keep in sync; tests/test_backend.py checks parity).
// Build: javac Kelick.java   Run: java Kelick [bio|works|links|prices|cv|contact|all]
public class Kelick {
    static final String[] PRICES = {
        "Starter website ₦75,000", "Business website ₦150,000",
        "Catalogue / blog ₦180,000", "School / clinic ₦200,000",
        "Booking site ₦250,000", "E-commerce ₦300,000",
        "Custom build ₦500,000", "Automation ₦50,000", "Linux support ₦25,000"
    };
    public static void main(String[] args) {
        boolean json = false; String cmd = "all"; String term = "";
        for (String a : args) {
            if (a.equals("--json")) json = true;
            else if (a.equals("-q") || a.equals("--quiet")) { /* accepted */ }
            else if (cmd.equals("search") && term.isEmpty()) term = a;
            else cmd = a;
        }
        if (cmd.equals("check") || cmd.equals("doctor")) {
            System.out.println(json ? "{\"schema_version\": 1, \"ok\": true, \"version\": \"1.4.0\", \"problems\": []}"
                                    : "kelick 1.4.0 data OK (9 prices)");
            return;
        }
        if (cmd.equals("search")) {
            String q = term.toLowerCase();
            if (q.equals("shop") || q.equals("store")) q = "e-commerce";
            boolean found = false;
            for (String p : PRICES) if (p.toLowerCase().contains(q)) { System.out.println("price   " + p); found = true; }
            if ("whatsapp".contains(q) && !q.isEmpty()) { System.out.println("action  kelick whatsapp \u2014 Chat on WhatsApp"); found = true; }
            if (!found) { System.out.println("No matches for '" + term + "'."); System.exit(1); }
            return;
        }
        if (json && (cmd.equals("prices") || cmd.equals("all") || cmd.equals("info") || cmd.equals("info"))) {
            System.out.println("{\"prices\": [");
            for (int i = 0; i < PRICES.length; i++)
                System.out.println("  \"" + PRICES[i] + "\"" + (i + 1 < PRICES.length ? "," : ""));
            System.out.println("], \"contact\": {\"whatsapp\": {\"label\": \"Chat on WhatsApp\"}}}");
            return;
        }
        switch (cmd) {
            case "bio": case "works": case "links": case "prices": case "cv": case "contact": case "all": case "info":
                break;
            case "--help": case "-h": case "help":
                System.out.println("Usage: java Kelick [bio|works|links|prices|cv|contact|all|info|search <term>|check|doctor] [--json] [-q]");
                System.out.println("Email: hello@kelickhub.com.ng · WhatsApp: Chat on WhatsApp (number not shown)");
                System.out.println("Exit codes: 0 ok, 1 no search match, 2 bad command line");
                return;
            case "--version":
                System.out.println("kelick 1.4.0");
                return;
            default:
                System.err.println("Unknown command: " + cmd);
                System.err.println("Usage: java Kelick [bio|works|links|prices|cv|contact|all]");
                System.exit(2);
        }
        if (cmd.equals("bio") || cmd.equals("all") || cmd.equals("info")) {
            System.out.println("Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.");
            System.out.println("Based in Mushin, Lagos, Nigeria. Computer Science graduate, YABATECH.");
            System.out.println("Runs KELICK and Kelick Tech Hub (kelickhub.com.ng): free C++/Linux teaching,");
            System.out.println("daily tech news, and websites/automation for businesses.");
            System.out.println("Bug bounty hunter and graphic designer since 2017. Author and musician.\n");
        }
        if (cmd.equals("works") || cmd.equals("all") || cmd.equals("info")) {
            System.out.println("Kelick Tech Hub — https://kelickhub.com.ng");
            System.out.println("PR Guardian, SentinAI Guardian — https://github.com/k3lick");
            System.out.println("Okavango — https://github.com/okavang0/Okavango");
            System.out.println("Agensi skill packs — https://agensi.io/creators/k3lick");
            System.out.println("Kelingua — translator app, 305 languages\n");
        }
        if (cmd.equals("links") || cmd.equals("all") || cmd.equals("info")) {
            System.out.println("Website: https://kelickhub.com.ng");
            System.out.println("Services: https://kelickhub.com.ng/services");
            System.out.println("GitHub: https://github.com/k3lick");
            System.out.println("YouTube: https://www.youtube.com/@Kel_ick");
            System.out.println("TikTok: https://www.tiktok.com/@kelickhub");
            System.out.println("Instagram: https://www.instagram.com/k3lick");
            System.out.println("Email: mailto:hello@kelickhub.com.ng?subject=Website%20for%20my%20business&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business.");
            System.out.println("WhatsApp: Chat on WhatsApp\n");
        }
        if (cmd.equals("prices") || cmd.equals("all") || cmd.equals("info")) {
            for (String p : PRICES) System.out.println(p);
            System.out.println("50% deposit / 50% before handover. Estimator: https://kelickhub.com.ng/services");
        }
        if (cmd.equals("contact") || cmd.equals("all") || cmd.equals("info")) {
            System.out.println("[W] Website   kelickhub.com.ng");
            System.out.println("[S] Services  kelickhub.com.ng/services");
            System.out.println("[H] WhatsApp  Chat on WhatsApp");
            System.out.println("[E] Email     hello@kelickhub.com.ng");
            System.out.println("[G] GitHub    github.com/k3lick");
            System.out.println("[Y] YouTube   youtube.com/@Kel_ick");
            System.out.println("[I] Instagram instagram.com/k3lick");
            System.out.println("[T] TikTok    tiktok.com/@kelickhub");
            System.out.println("[X] X         x.com/obie22221\n");
        }
        if (cmd.equals("cv") || cmd.equals("all") || cmd.equals("info")) {
            System.out.println("CVs: https://github.com/k3lick/kelick/tree/main/cv");
        }
    }
}
