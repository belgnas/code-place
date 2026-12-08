package 可变参数练习;

public class VarargsDemo {
    public static void printAll(String label, String... items) {
        System.out.println(label);
        System.out.println("items.length = " + items.length);
        System.out.println("items.getClass().getName() = " + items.getClass().getName());
        for (String item : items) {
            System.out.println(item);
        }
    }

    public static void main(String[] args) {
        printAll("零个参数：");

        System.out.println("-----------------");
        printAll("三个参数：", "A", "B", "C");
        
        System.out.println("-----------------");
        String[] arr = {"A", "B", "C", "D"};
        printAll("传数组：", arr);
        
    }
}
