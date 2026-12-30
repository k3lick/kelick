// Kelick — Obi Emeka profile, Java edition. Data mirrors python/kelick/data.py
// (single source of truth — keep in sync; tests/test_backend.py checks parity).
// Build: javac Kelick.java   Run: java Kelick [bio|works|links|prices|cv|all]
public class Kelick {
    static final String[] PRICES = {
        "Starter website ₦75,000", "Business website ₦150,000",
        "Catalogue / blog ₦180,000", "School / clinic ₦200,000",
        "Booking site ₦250,000", "E-commerce ₦300,000",
        "Custom build ₦500,000", "Automation ₦50,000", "Linux support ₦25,000"
    };
    public static void main(String[] args) {
        String cmd = args.length > 0 ? args[0] : "all";
        switch (cmd) {
            case "bio": case "works": case "links": case "prices": case "cv": case "all":
                break;
            case "--help": case "-h":
                System.out.println("Usage: java Kelick [bio|works|links|prices|cv|all]");
                return;
            default:
                System.err.println("Unknown command: " + cmd);
                System.err.println("Usage: java Kelick [bio|works|links|prices|cv|all]");
                System.exit(2);
        }
        if (cmd.equals("bio") || cmd.equals("all")) {
            System.out.println("Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.");
            System.out.println("Based in Mushin, Lagos, Nigeria. Computer Science graduate, YABATECH.");
            System.out.println("Runs KELICK and Kelick Tech Hub (kelickhub.com.ng): free C++/Linux teaching,");
            System.out.println("daily tech news, and websites/automation for businesses.");
            System.out.println("Bug bounty hunter and graphic designer since 2017. Author and musician.\n");
        }
        if (cmd.equals("works") || cmd.equals("all")) {
            System.out.println("Kelick Tech Hub — https://kelickhub.com.ng");
            System.out.println("PR Guardian, SentinAI Guardian — https://github.com/k3lick");
            System.out.println("Okavango — https://github.com/okavang0/Okavango");
            System.out.println("Agensi skill packs — https://agensi.io/creators/k3lick");
            System.out.println("Kelingua — translator app, 305 languages\n");
        }
        if (cmd.equals("links") || cmd.equals("all")) {
            System.out.println("Website: https://kelickhub.com.ng");
            System.out.println("Services: https://kelickhub.com.ng/services");
            System.out.println("GitHub: https://github.com/k3lick");
            System.out.println("YouTube: https://www.youtube.com/@Kel_ick");
            System.out.println("TikTok: https://www.tiktok.com/@kelickhub");
            System.out.println("Instagram: https://www.instagram.com/k3lick");
            System.out.println("Email: mailto:obie22221@gmail.com?subject=Website%20for%20my%20business&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business.");
            System.out.println("WhatsApp: https://wa.me/2348066048530?text=Hello%20Kelick%2C%20I%20need%20a%20website%20for%20my%20business.\n");
        }
        if (cmd.equals("prices") || cmd.equals("all")) {
            for (String p : PRICES) System.out.println(p);
            System.out.println("50% deposit / 50% before handover. Estimator: https://kelickhub.com.ng/services");
        }
        if (cmd.equals("cv") || cmd.equals("all")) {
            System.out.println("CVs: https://github.com/k3lick/kelick/tree/main/cv");
        }
    }
}
