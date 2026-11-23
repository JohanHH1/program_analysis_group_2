package guardcheck;

public class GuardCases {
    public static int guardedBoth(int input) {
        int[] values = new int[5];
        if (input >= 0 && input < values.length) return values[input];
        return 0;
    }

    public static int guardedEarlyReturn(int input) {
        int[] values = new int[5];
        if (input < 0 || input >= values.length) return 0;
        return values[input];
    }

    public static int guardedOffset(int input) {
        int[] values = new int[5];
        if (input >= 0 && input < 4) return values[input + 1];
        return 0;
    }

    public static int inclusiveUpper(int input) {
        int[] values = new int[5];
        if (input >= 0 && input <= values.length) return values[input];
        return 0;
    }

    public static int lowerBoundOnly(int input) {
        int[] values = new int[5];
        if (input >= 0) return values[input];
        return 0;
    }

    public static int upperBoundOnly(int input) {
        int[] values = new int[5];
        if (input < values.length) return values[input];
        return 0;
    }

    public static void lengthGrowth() {
        int[] values = new int[1];
        while (true) {
            values = new int[values.length + 1];
        }
    }

    public static void main(String[] args) {
        int input = Integer.parseInt(args[1]);
        try {
            switch (args[0]) {
                case "guardedBoth" -> guardedBoth(input);
                case "guardedEarlyReturn" -> guardedEarlyReturn(input);
                case "guardedOffset" -> guardedOffset(input);
                case "inclusiveUpper" -> inclusiveUpper(input);
                case "lowerBoundOnly" -> lowerBoundOnly(input);
                case "upperBoundOnly" -> upperBoundOnly(input);
                default -> throw new IllegalArgumentException(args[0]);
            }
            System.out.println("ok");
        } catch (ArrayIndexOutOfBoundsException error) {
            System.out.println("out of bounds");
        }
    }
}
