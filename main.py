# --- TEST CASE 1 ---
# Dữ liệu gửi lên: student_id = "SV001", course_id = 1
# Kết quả hiện tại: Hệ thống vẫn cho phép đăng ký thành công và trả về HTTP 200 OK.
# Kết quả đúng mong muốn: Hệ thống phải chặn lại và báo lỗi học viên đã đăng ký khóa học này (HTTP 400 Bad Request).
# Lỗi phát hiện: API không kiểm tra cặp dữ liệu (student_id và course_id) xem đã tồn tại đồng thời trong hệ thống hay chưa.

# --- TEST CASE 2 ---
# Dữ liệu gửi lên: student_id = "SV002", course_id = 1
# Kết quả hiện tại: Hệ thống vẫn tạo thêm một bản ghi đăng ký trùng lặp mới và trả về HTTP 200 OK.
# Kết quả đúng mong muốn: Hệ thống phải từ chối và trả về mã lỗi phù hợp (HTTP 400 Bad Request).
# Lỗi phát hiện: Cho phép một học viên đăng ký trùng một khóa học nhiều lần, làm sai lệch dữ liệu thống kê lớp học.

# --- TEST CASE 3 ---
# Dữ liệu gửi lên: Gửi bất kỳ request hợp lệ nào chưa từng đăng ký (Ví dụ: student_id = "SV003", course_id = 2)
# Kết quả hiện tại: Trả về HTTP status code 200 OK.
# Kết quả đúng mong muốn: Trả về HTTP status code 201 Created.
# Lỗi phát hiện: API trả sai HTTP Status Code tiêu chuẩn theo thiết kế của phương thức POST khi tạo mới bản ghi đăng ký thành công.

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

enrollments = [
    {
        "id": 1,
        "student_id": "SV001",
        "course_id": 1
    },
    {
        "id": 2,
        "student_id": "SV002",
        "course_id": 1
    }
]

class EnrollmentCreate(BaseModel):
    student_id: str
    course_id: int

@app.post("/enrollments", status_code = 201)
def create_enrollment(enrollment: EnrollmentCreate):
    
    for e in enrollments:
        if e["student_id"] == enrollment.student_id and e["course_id"] == enrollment.course_id:
            raise HTTPException(
                status_code = 400,
                detail = "Học viên đã tồn tại trong danh sách đăng ký khóa học này."
            )
            
    new_enrollment = {
        "id": len(enrollments) + 1,
        "student_id": enrollment.student_id,
        "course_id": enrollment.course_id
    }
    enrollments.append(new_enrollment)
    
    return {
        "message": "Enroll successfully",
        "data": new_enrollment
    }
