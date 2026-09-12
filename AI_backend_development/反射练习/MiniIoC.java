import java.lang.reflect.Field;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 迷你 IoC 容器：用反射 + 注解模拟 Spring IoC 的核心流程。
 *
 * 蓝图五步：
 *   1. 拿到一批类名（模拟包扫描）
 *   2. 类上有 @Component → 创建对象放进 Map
 *   3. 遍历容器里每个对象的每个字段
 *   4. 字段上有 @Inject → 从 Map 按类型找依赖 → 塞进字段
 *   5. 对外提供 getBean(名字) 取对象
 */
public class MiniIoC {

    /** 容器本质：一个大 Map。key = 类名，value = 容器创建的对象（bean）。 */
    private final Map<String, Object> beans = new HashMap<>();

    // 2. 启动容器
    /** 启动容器：先创建所有 bean，再统一注入（两阶段，顺序无关）。 */
    public void init(List<String> classNames) throws Exception {
        createBeans(classNames); // 根据类名列表创建对象
        injectDependencies(); // 统一注入依赖
    }

    /** 蓝图第 5 步：对外取 bean。返回 Object，调用方自行强转。 */
    public Object getBean(String className) {
        return beans.get(className);
    }

    // 3. 根据类名创建对象
    /** 蓝图第 2 步：读标签、造对象、进 Map。 */
    private void createBeans(List<String> classNames) throws Exception {
        for (String className : classNames) {
            // ① 拿字符串找类（模拟包扫描的产物）
            Class<?> clazz = Class.forName(className);

            // ② 没有 @Component 标签的类，容器不管
            if (!clazz.isAnnotationPresent(Component.class)) {
                continue;
            }

            // ③ 反射调无参构造创建对象
            Object bean = clazz.getDeclaredConstructor().newInstance();

            // ④ 放进 Map
            beans.put(className, bean);
            System.out.println("[容器] 创建 bean：" + className);
        }
    }

    /** 蓝图第 3、4 步：遍历字段，读 @Inject，按类型找依赖并注入。 */
    private void injectDependencies() throws Exception {
        for (Object bean : beans.values()) {
            // 反推的结果是得到字段的 Class 对象，比如：userService字段就得到UserService.class，name（字符串类型）字段就得到String.class
            // bean.getClass()：运行时从对象反推它的 Class（循环变量是 Object，编译期不知道是谁）
            for (Field field : bean.getClass().getDeclaredFields()) {

                // ⑤ 字段上没有 @Inject 就跳过
                if (!field.isAnnotationPresent(Inject.class)) {
                    continue;
                }

                // ⑥ 撬锁：private 字段也能写
                field.setAccessible(true);

                // ⑦ 按字段类型找依赖：
                //    field.getType() → UserService.class
                //    .getName()      → "UserService"，正好是 Map 的 key
                Object dependency = beans.get(field.getType().getName());

                // ⑧ 塞进字段（找不到时 dependency 为 null——静默失败陷阱）
                field.set(bean, dependency);
                System.out.println("[容器] 注入："
                        + bean.getClass().getSimpleName()
                        + "." + field.getName());
            }
        }
    }

    public static void main(String[] args) throws Exception {
        // 创建一个空容器
        MiniIoC container = new MiniIoC();

        // 2. 传入类名列表，先创建所有 bean，再统一注入
        // List.of(...) 模拟包扫描产物（真 Spring 扫目录得到的就是这样一串类名）
        container.init(List.of("UserService", "OrderService"));

        // getBean 返回 Object，需要强转
        OrderService orderService = (OrderService) container.getBean("OrderService");
        orderService.createOrder("张三");
    }
}
