create table students (
    id serial primary key, 
    full_name text not null,
    email text not null unique,
    date_of_birth date,
    enrollment_date date default current_date 
    );

create table courses (
    id serial primary key,
    course_name text not null,
    mentor_name text not null,
    credits integer not null check (credits > 0)
);

create table grades (
    id serial primary key,
    student_id integer not null references students(id),
    course_id integer not null references courses(id),
    grade real not null check (grade >= 0 and grade <= 100),
    UNIQUE (student_id, course_id)
);


insert into courses (course_name, mentor_name, credits)
values ('Databases', 'John Wick', 4),
       ('Statistics', 'Mary Magdalene', 3),
       ('Algorithms', 'David Lynch', 5);

insert into students (full_name, email, date_of_birth)
values  ('Alice Bane', 'alice@example.com', '2002-05-12'),
        ('Bob Chester', 'bob@example.com', '2001-09-02'),
        ('Charlie Davis', 'charlie@example.com', '2000-01-15');


insert into grades (student_id, course_id, grade)
values (1, 1, 90.5),
       (1, 2, 84.0),
       (2, 1, 79.5),
       (2, 3, 98.0),
       (3, 2, 83.0);

SELECT * FROM students;

SELECT * FROM courses;

SELECT * FROM grades;


SELECT
    students.full_name,
    courses.course_name,
    grades.grade
FROM grades
JOIN students ON grades.student_id = students.id
JOIN courses ON grades.course_id = courses.id;


update students
set email = 'alice.bane@example.com'
where id = 1;

update students
set date_of_birth = '2000-11-13'
where id = 2;

delete from grades 
where student_id = 3;

delete from students 
where id = 3;

SELECT
    s.full_name,
    c.course_name,
    g.grade
FROM grades g
JOIN students s ON s.id = g.student_id
JOIN courses c ON c.id = g.course_id;




