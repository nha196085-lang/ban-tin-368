---
name: ban-tin-368
description: Làm và đăng bản tin kinh tế - thời sự ~5 phút (giọng AI tiếng Việt) lên kênh YouTube "TIN TỨC 368" (sáng 5:15, tối 21:15). Dùng khi người dùng bảo làm/chạy/đăng bản tin sáng hoặc tối.
---

# Bản tin TIN TỨC 368

Kênh: https://www.youtube.com/channel/UC_AKMZV0C3NflBI-XNtd8hQ (@trannha-h2v). Người dùng nói tiếng Việt, múi giờ Asia/Ho_Chi_Minh. Trả lời và viết video bằng tiếng Việt.

## Yêu cầu cố định (người dùng đã nói, không được bỏ)
- Mỗi ngày 2 bản: sáng 5:15, tối 21:15. Mỗi bản ~5 phút (chấp nhận 4:45–5:40), 10 tin.
- Chủ đề: kinh tế Việt Nam, bất động sản, vĩ mô và chính sách, lãi suất ngân hàng, đầu tư công, tin thế giới (chiến sự Nga – Ukraine, Trung Đông, Mỹ, Trung Quốc, chính sách tiền tệ), vấn đề liên quan Việt Nam. Mỗi bản phủ đủ các mảng này, không lặp góc tin của bản trước (xem content.json của các bản gần nhất trong kho GitHub).
- **Phần mở đầu phải ĐỌC LÊN thống kê tin chính trước khi vào chi tiết.** Sau câu chào, đọc lần lượt cả 10 tin: "Thứ nhất là …", "Thứ hai là …", … "Thứ mười là …", mỗi tin một câu ngắn (~8–12 từ). Slide mở đầu hiện dần các dòng tin đúng nhịp đọc. Chỉ hiện trên hình mà không đọc là SAI (người dùng đã phàn nàn).
- Câu mở đầu đúng mẫu: "Xin chào quý vị. Bản tin tối ngày D tháng M gồm những tin chính như sau." (sáng thì "Bản tin sáng ngày…"). Không nói thứ trong tuần, không nói "Hôm nay là…".
- Không có phần "Góc nhìn". Không bình luận quan điểm riêng, chỉ tường thuật có nguồn; số liệu và phát ngôn gắn với nguồn ("theo…", "phía Ukraine cho biết…").
- Giọng đọc: giọng gốc (không làm "ấm" hơn), chậm, ngắt nghỉ tự nhiên như người thật, không mất chữ.
- Kết: "Đó là những tin chính trong bản tin tối nay. Xin quý vị đăng ký kênh và bật thông báo để không bỏ lỡ bản tin tiếp theo. Hẹn gặp lại quý vị vào sáng mai." (bản sáng: "…vào tối nay").
- Tự động đăng lên kênh. Mặc định chế độ **không công khai (unlisted)**; chỉ công khai khi người dùng bảo.

## Quy trình
1. **Tìm tin** bằng WebSearch (chế độ extended cho tin mới), 10 mảng ở trên, mỗi tin ≥2 nguồn khi có. Chỉ dùng số liệu đọc được trong kết quả tìm kiếm. Ưu tiên báo chính thống (VTV, TTXVN, Nhân dân, VnExpress, Dân trí, Tiền Phong, Reuters, AP…).
2. **Viết content.json** (mẫu đầy đủ: references/content.example.json): `date`, `edition` ("sáng"|"tối"), `intro{script,spoken,headlines[10]}`, `stories[10]{tag,title,bullets[3-4],script,spoken,sources[{name,url}]}`, `outro{script,spoken}`, `thumb{line1≤14,line2≤18,sub}`.
   - `script` = chữ hiện/phụ đề (viết số: 18,5%). `spoken` = lời đọc (viết số thành chữ, phiên âm tên riêng). Hai bản phải có CÙNG số câu (tách theo `[.:]` + khoảng trắng); tránh "TP." và dấu chấm trong số.
   - Mỗi tin 3–4 câu, ~60–70 từ (≈25–30 giây). Phẩy ngắt mỗi 6–12 từ, mỗi cụm ≥4 từ. Từ ghi trong `spoken` bằng dấu phẩy mềm "⸴" cho chữ cái đọc rời ("ét⸴ giây⸴ xi").
   - Ngày 1–10 đọc "mùng": "mùng bảy tháng mười hai". "Chính phủ", "Thủ tướng"… viết như bình thường.
   - Phiên âm đã dùng: Fed→Phét, Trump→Trăm, Putin→Pu tin, Israel→I xra en, Gaza→Ga da, Hamas→Ha mát, Houthi→Hu thi, Ukraine→U crai na, Zelensky→Dê len xki, Izium→I di um, Iran→I ran, Riyadh→Ri át, Singapore→Xin ga po, Netanyahu→Nê ta ni a hu, Eisenkot→Ai xen cót, Gadi→Ga đi, Zaporizhzhia→Da pô rít gia, Yemen→Y ê men.
   - Phần mở đầu: `script`/`spoken` = chào + câu ngày + 10 câu "Thứ N là …" (12 câu); `headlines` 10 dòng ngắn cho slide.
3. **Dựng**: `cp -r <skill>/scripts ~/bantin && cd ~/bantin && cp <content.json> . && ./run.sh` (lần đầu tự cài piper-tts, sherpa-onnx và tải 2 model từ GitHub; ~vài phút). Chạy lại sau khi sửa chữ: `./run.sh keep` (giữ các cụm đã kiểm tra, rất nhanh).
   - Cuối log có "cụm: N còn lỗi: M". Nếu M>0 sẽ in các cụm bị ASR nghe sai. Cách sửa đã hiệu quả: bỏ dấu phẩy ngay cạnh cụm lỗi, hoặc đổi từ ("Lãi vay"→"Lãi suất vay", "dự báo"→"nhận định", "đang"→"hiện"). Lặp `./run.sh keep` đến khi M=0.
   - `python3 chapters.py` in THOI_LUONG và mốc chương. Quá 5:40 thì cắt câu cuối của vài tin (sửa cả `script` lẫn `spoken`, bỏ bullet tương ứng và nguồn không còn dùng).
   - `python3 render.py --preview` tạo build/preview_*.png; xem slide mở đầu và 1–2 tin dài nhất (chữ không tràn dòng). Xem thumbnail "Thumbnail <toi|sang> YYYY-MM-DD.png".
   - `python3 make_description.py` tạo "Ban tin <toi|sang> YYYY-MM-DD.txt" (tiêu đề, mô tả có mục lục và nguồn, tags, kịch bản) và /tmp/desc.txt, /tmp/title.txt, /tmp/tags.json.
4. **Gửi file cho người dùng TRƯỚC khi đăng** bằng SendUserFile (video, thumbnail, .srt, file mô tả), tên file chỉ gồm chữ, số, khoảng trắng, `. _ -`.
5. **Đăng GitHub** (kho công khai `nha196085-lang/ban-tin-368`, nhánh main; nếu chưa có trong phiên thì mcp__claude-code-remote__add_repo với access=push rồi clone): tạo thư mục `YYYY-MM-DD-<sang|toi>` chứa `ban-tin.mp4`, `thumbnail.png`, `ban-tin.srt`, `content.json`. Commit rồi `git -c push.negotiate=true push origin HEAD:main`. Kiểm tra `curl -sS -o /dev/null -w "%{http_code}" -r 0-1023 https://raw.githubusercontent.com/nha196085-lang/ban-tin-368/main/<thư mục>/ban-tin.mp4` ra 200/206. Dòng cuối commit message: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` và `Claude-Session: <link phiên>`.
6. **Đăng YouTube qua Zapier** (tải schema bằng ToolSearch "select:mcp__Zapier__youtube_upload_video,mcp__Zapier__youtube_update_video_thumbnail"): `youtube_upload_video` với title, description (nội dung /tmp/desc.txt), video = raw URL mp4, thumbnail = raw URL png, tags, privacy_status "unlisted", made_for_kids false, default_language "vi", default_audio_language "vi", notify_subscribers false, output_hint. Sau đó `youtube_update_video_thumbnail` (kết quả có thể trả null; vẫn báo người dùng kiểm tra thumbnail trong Studio). `youtube_find_video` không thấy video unlisted, đừng dùng để kiểm tra.
7. **Báo người dùng** (tiếng Việt, ngắn): link video, thời lượng, và việc họ phải làm tay: tải file .srt lên Phụ đề trong Studio; đổi sang công khai sau khi nghe lại; kiểm tra thumbnail. Nếu có sai sót (ví dụ đăng lại bản sửa) nói rõ và nhắc xóa bản cũ.

## Lưu ý khi chạy theo lịch (phiên mới, không có hội thoại cũ)
- Không có ai trả lời câu hỏi: chọn cách hiểu hợp lý nhất, vẫn làm đủ quy trình.
- Phải gửi file bằng SendUserFile trước bước đăng, để dù Zapier/GitHub lỗi người dùng vẫn nhận được video.
- Nếu Zapier hoặc GitHub không dùng được trong phiên, nói đúng bước nào lỗi; không im lặng bỏ qua.
- Trước khi dựng, kiểm tra kho GitHub xem bản cùng kỳ đã có chưa để khỏi làm trùng.
