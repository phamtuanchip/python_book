// Compare.java
public class Compare {
    public static void main(String[] args) {
        int[] sales = {45_000, -1, 25_000};
        long total = 0;
        for (int sale : sales) {
            if (sale > 0) {
                total += sale;
            }
        }
        System.out.println(total);
    }
}
