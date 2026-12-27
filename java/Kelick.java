// Kelick — Obi Emeka profile, Java edition.
// Build: javac Kelick.java   Run: java Kelick [bio|works|links|prices]
public class Kelick {
    public static void main(String[] args) {
        String cmd = args.length > 0 ? args[0] : "all";
        if (cmd.equals("bio") || cmd.equals("all")) {
            System.out.println("Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.");
            System.out.println("Mushin, Lagos, Nigeria. Computer Science, YABATECH.");
            System.out.println("KELICK + Kelick Tech Hub: https://kelickhub.com.ng\n");
        }
        if (cmd.equals("works") || cmd.equals("all")) {
            System.out.println("Works: Kelick Tech Hub, PR Guardian, SentinAI Guardian,");
            System.out.println("Okavango (Nigeria team), Agensi skill packs, Kelingua.\n");
        }
        if (cmd.equals("links") || cmd.equals("all")) {
            System.out.println("GitHub: https://github.com/k3lick/kelick");
            System.out.println("YouTube: https://www.youtube.com/@Kel_ick");
            System.out.println("Email: 01kelick@gmail.com  WhatsApp: 0806 604 8530\n");
        }
        if (cmd.equals("prices") || cmd.equals("all")) {
            System.out.println("Services from \u20A675,000. Estimator: https://kelickhub.com.ng/services");
        }
    }
}
