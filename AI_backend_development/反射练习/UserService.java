/**
 * 被依赖的一方：贴了 @Component，交给容器管理。
 * 注意：类本身完全不知道容器的存在。
 */
@Component
public class UserService {

    public void register(String name) {
        System.out.println("注册用户：" + name);
    }
}
