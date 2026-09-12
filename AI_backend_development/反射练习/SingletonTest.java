/**
 * 验证：getBean 返回的是同一个对象，不是副本。
 */
public class SingletonTest {

    public static void main(String[] args) throws Exception {
        MiniIoC container = new MiniIoC();
        container.init(java.util.List.of("UserService", "OrderService"));

        OrderService a = (OrderService) container.getBean("OrderService");
        OrderService b = (OrderService) container.getBean("OrderService");

        // == 比的是"是不是同一个对象"（同一个引用）
        System.out.println("两次 getBean 拿到同一个对象吗？" + (a == b));
    }
}
