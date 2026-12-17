# math-timo — Bộ đề thi Olympic Toán học quốc tế TIMO (Lớp 1–9)

Kho số hóa thuần đề toán **TIMO (Thailand International Mathematical Olympiad)** từ **Lớp 1 đến Lớp 9** sang định dạng web Jekyll + MathJax + hình vẽ vector SVG.

- **Nội dung**: 9 khối lớp (`lop-01`–`lop-09`), mỗi khối gồm 10 đề thi (5 đề Vòng loại quốc gia + 5 đề Vòng chung kết quốc gia) = **90 đề thi song ngữ Anh–Việt (2.250 câu hỏi)** kèm đáp án và lời giải chi tiết.
- **Kiểm tra chất lượng**:
  - `python3 tools/check_latex.py --root timo --quiet`
  - `python3 tools/timo/qa_check.py`
