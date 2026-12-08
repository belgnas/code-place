package io.github.belgnas.bookapi;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import io.github.belgnas.bookapi.Book;

@RestController
public class HelloController {
    @GetMapping("/")
    public String hello() {
        return "book-api is running";
    }

    @GetMapping("/hello")
    public String helloWorld() {
        return "Hello World";
    }

    @GetMapping("/book")
    public Book getBook() {
        // return new Book("三体", "刘慈欣", 45.0); // 直接返回一个Book对象
        return bookService.getBook(); // 从服务层获取Book对象
    }

    // 从服务层获取书
    private final BookService bookService;
    public HelloController(BookService bookService) {
        this.bookService = bookService;
    }
}
