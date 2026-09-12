/**
 * 依赖别人的一方：userService 字段只声明、不 new。
 * 创建权交给容器——这就是"控制反转"落到代码上的样子。
 */
@Component
public class OrderService {

    @Inject
    private UserService userService;   // 没有 = new UserService()

    public void createOrder(String name) {
        userService.register(name);
        System.out.println("为 " + name + " 创建订单");
    }
}
