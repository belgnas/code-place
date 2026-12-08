package io.github.belgnas.bookapi;

// 书服务层
import org.springframework.stereotype.Service;

@Service
public class BookService {
    public Book getBook() {
        return new Book("三体", "刘慈欣", 45.0);
    }
}
