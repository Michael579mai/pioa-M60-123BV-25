from abc import ABC, abstractmethod
type StudentRecord = tuple[int, str, str, int, str]


class BaseStudentDB(ABC):
    @abstractmethod
    def add(self, student_id: int, first_name: str, second_name: str,
            age: int, sex: str) -> StudentRecord:
        pass

    @abstractmethod
    def select(self,
               student_id: int | None = None,
               first_name: str | None = None,
               second_name: str | None = None,
               age: int | None = None,
               sex: str | None = None) -> list[StudentRecord]:
        pass

    @abstractmethod
    def update(self,
               student_id: int | None = None,
               first_name: str | None = None,
               second_name: str | None = None,
               age: int | None = None,
               sex: str | None = None,
               new_first_name: str | None = None,
               new_second_name: str | None = None,
               new_age: int | None = None,
               new_sex: str | None = None) -> list[StudentRecord]:
        pass

    @abstractmethod
    def delete(self,
               student_id: int | None = None,
               first_name: str | None = None,
               second_name: str | None = None,
               age: int | None = None,
               sex: str | None = None) -> list[StudentRecord] | None:
        pass

    @abstractmethod
    def get_header(self) -> str:
        pass

