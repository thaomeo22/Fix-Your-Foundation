# Style dựng video — Fix Your Foundation

Video tham chiếu: `style/video-mau.mp4` (xem bằng `ffmpeg … tile` trước khi dựng video đầu tiên của phiên).
Có 2 kiểu dựng, ghi trong `project.json` → `"kieu"`:

| `kieu` | Khi nào | Tiếng (`audio`) | Chữ |
|---|---|---|---|
| `noi` (mặc định) | Chủ kênh nói thẳng vào máy, có mic | `voice` | chữ động theo lời (`graphics.py` + `lines.txt`) |
| `montage` | Chỉ có cảnh thao tác, không lời | `ambient` hoặc `mute` | không có (hoặc vài chữ tiêu đề nếu chủ kênh xin) |

## Khung hình
- 1080×1920, 30fps, dài đúng bằng tổng các đoạn trong `edl.txt`.
- Clip gốc 4K dọc → thu nhỏ, giữ nét. Clip ngang sẽ bị cắt 2 bên: báo chủ kênh.
- Chỉnh màu mặc định (ấm, nhẹ): `eq=contrast=1.04:saturation=1.05:brightness=0.01,colortemperature=temperature=5400:mix=0.35`.
  Ghi đè bằng `project.json` → `"grade"` nếu cảnh quá vàng (vd phòng trắng).
- **Không làm đẹp mặt / chỉnh dáng tự động.**

## Kiểu `noi` — talking-head có tiếng trực tiếp
- **Chọn take:** đọc `takes.txt`. Câu nào nói nhiều lần → lấy lần **cuối cùng nói trơn tru**. Bỏ câu vấp, ậm ừ, khoảng lặng.
- **Nhảy cắt (jump cut)** giữa các câu: cắt sát từ đầu/cuối (chừa ~0,08s trước, ~0,12s sau). Không để lặng > 0,3s.
- **Đổi cỡ cảnh** mỗi 1–3 câu: đổi góc máy (clip khác) hoặc punch-in `zoom 1.12–1.2` trên cùng clip. Hai đoạn liền nhau cùng clip thì phải khác zoom.
- Thứ tự góc gợi ý theo video mẫu: chính diện ngồi ghế (hook) → góc cao nhìn xuống (lời hứa) → cận cầm máy selfie (giới thiệu) → chính diện (uy tín, hoài nghi) → qua vai nhìn màn hình / cảnh thao tác (dữ liệu, `cover=`) → chính diện (kết quả) → nghiêng ở bàn làm việc (con số trước/sau) → chính diện (kết).
- Cảnh thao tác chứng minh (sản phẩm, màn hình, tay làm) chèn bằng `cover=<clip>@<giây>` — tiếng vẫn là lời nói.

### Chữ động (`pipeline/gfx/lib.py`)
- **Mọi câu nói đều hiện chữ**, từng cụm 2–4 chữ, ở vùng **trên đầu người** (mặc định `y=300`; đổi theo góc máy bằng `captions(y=[(giây, y)])`). Không dùng phụ đề dưới đáy.
- Chữ hiện **từng từ đúng lúc nói** (bật nhẹ lên). Cụm sau thay cụm trước, không chồng.
- Font: serif **Newsreader** trắng kem (chữ thường) · **Inter Tight 800** (nhấn) · **Great Vibes** (viết tay).
- Đánh dấu trong `lines.txt`:
  - `**chữ**` nhấn vàng chanh `#eef36a` — từ khoá cảm xúc (vd **so**, **chuyên nghiệp**). Tối đa 1 lần / 2 câu.
  - `__chữ__` viết tay to — tính từ "đắt giá" (vd __Professional__, __skeptical__).
  - `!!chữ!!` số liệu / chữ chốt cực to (vd !!300 triệu!!, !!3–4 giờ!!).
  - `((chữ))` vòng elip — chỗ đảo ngược / mốc thời gian (vd ((không tin)), ((2 tháng))).
  - `//` dòng phụ nhỏ lệch phải ("vì // trông nó"), `|` ngắt cụm.
- Đồ hoạ phụ (chỉ khi có lý do):
  - `title_card` tên series + số tập lúc câu giới thiệu "Welcome back to Fix Your Foundation. Episode …" (series dùng lại từ 03/12/2026).
  - `card` ảnh chụp màn hình bằng chứng (bài báo, biểu đồ) ở nửa trên + dòng nguồn. Ẩn chữ lúc card hiện.
  - `counter` số chạy cho kết quả trước → sau. `img` logo/sản phẩm nhỏ bay cạnh chữ. `cloud` rải các từ quanh 1 chữ to.
- Không che mặt: đồ hoạ trong vùng y 120–700 hoặc cạnh người.

### Hook text kiểu video mẫu 2 (chủ kênh thích, 05/12/2026)
Mẫu: `work/_ref/video-mau-2.mp4` (không commit). Khác kiểu chữ động ở trên:
- **Hook text** = tiêu đề 2 dòng, chữ sans đậm trắng, góc trên bên trái (khoảng y 8–12% khung), **hiện ngay khung đầu tiên** rồi tắt. Không hiệu ứng rườm rà.
- **Nháy hook** (đo từ video mẫu, 30fps): khung 0–1 hiện, 2 tắt, 3–4 hiện, 5 tắt, từ khung 6 hiện đứng yên. Video mẫu giữ hook ~1.5 s; tập 33 giữ tới ~6.5 s (hết câu mở đầu).
- **Phụ đề** nhỏ, sans hẹp màu vàng kem, 2–4 chữ, giữa khung ngang ngực; khi tay/vật che thì dời lên trên đầu. Cụm sau thay cụm trước.
- Dùng cảnh chèn (sổ tay, màn hình) đúng lúc lời nói nhắc tới, phụ đề vẫn chạy trên cảnh chèn.

### Thẻ giới thiệu tập — chữ đổi font liên tục (chủ kênh tự làm ở tập 33, muốn dùng lại, 06/12/2026)
Mẫu: tập 33, giây 12,7–17 (`work/33-thick-nail/src/rough3.mp4`). Cách chạy:
- Đoạn "Welcome back to Fix Your Foundation": chủ kênh nhảy cắt nhiều cảnh cận mặt (~1,9 s). Dòng **"Fix Your Foundation"** đứng yên giữa khung phía trên, chữ trắng có bóng, nhưng **đổi font cứ 2–3 khung một lần** (khoảng 0,08 s): sans đậm → sans mảnh → serif nghiêng → viết tay → sans tròn đậm → chữ hoa → serif đậm nghiêng → condensed hoa… khoảng 20 kiểu, không lặp liền nhau.
- Đúng lúc cắt sang cảnh rộng (chủ kênh ngồi ghế): chữ **chốt lại 1 font** (sans đậm, kiểu Montserrat Bold). Khoảng 2 khung sau hiện thêm 2 dòng xếp dưới: **"Episode 33"** (trắng đậm, nhỏ hơn) và **"To Build Thin Strong Nails"** (vàng, đậm nghiêng). Giữ khoảng 2,5 s rồi tắt gọn.
- Không trượt, không mờ dần: mọi thay đổi là cắt thẳng theo khung.
- Chủ kênh gửi video thô không có chữ này → Claude tự làm (code: `projects/33-thick-nail/graphics.py`, phần `INTRO`/`SHUF`). Dò 3 mốc cắt cảnh: bắt đầu nhảy cắt cận mặt, cắt sang cảnh rộng, cắt sang cảnh tiếp theo.
- Bản chốt (06/12): 3 dòng cùng một bảng màu của video. "Fix Your Foundation" Montserrat 800 trắng 74px, "Episode NN" Montserrat 700 trắng 54px, tên bài Montserrat 700 nghiêng màu vàng phụ đề `#f6f0a4` 60px. Bóng mềm nhẹ, chỉ để dễ đọc trên nền tường sáng.

### Nhãn từng bước (1 · 2 · 3) — nảy lên (chủ kênh yêu cầu, 06/12/2026)
Nhãn bước bật ra từ nhỏ, phóng quá cỡ rồi dội về (lò xo tắt dần ~0,4 s). Vòng số nảy trễ hơn chữ khoảng 0,08 s. Tên bước phải đúng kỹ thuật, ví dụ dùng "Thin at the tip" chứ không dùng "Thin free edge", vì thợ dũa mỏng phần tip và thường dũa bỏ hết phần móng thật mọc ra.

### Font (chủ kênh, 06/12/2026)
**Mọi chữ trong video chỉ dùng Montserrat và Open Sans.** Ngoại lệ duy nhất: lúc chữ đang đổi font ở thẻ giới thiệu tập. Tiêu đề, hook, nhãn, chữ trên ảnh và sơ đồ dùng Montserrat. Phụ đề và handle dùng Open Sans.

### Chữ to gấp đôi cho câu quan trọng (chủ kênh, 15/12/2026)
Câu chủ kênh muốn nhấn (highlight) → phụ đề **to gấp đôi** (Open Sans 800, 100px, cùng màu vàng kem), bật lên nhẹ, ngắt 2–3 dòng chủ động bằng `/` trong `lines.txt` (cú pháp `!!…!!`, xem `projects/34-over-filing`). Không quá 1 cụm to / 5–6 giây.

- Câu đã nằm trong hook text thì **không** làm phụ đề to (tránh lặp). Hook text làm to **gấp rưỡi** (120px) — chủ kênh, 15/12.
- Ảnh/clip ví dụ **không được che mặt** chủ kênh: đặt lệch trái (x ~80, rộng ≤ 500px) khi chủ kênh ngồi lệch phải khung (chủ kênh, 15/12).

### Bản vẽ minh hoạ ví von
Câu ví von (vd "think of it like building a house") → bản vẽ phẳng trên thẻ sáng chiếm nửa trên khung, các phần hiện dần theo đúng lời nói (nhà = gel, nền = nail plate, nền nứt + nhà nghiêng ở "weak foundation"). Chủ kênh cho phép thẻ che mặt lúc đó; tắt thẻ trước câu có biểu cảm đẹp chủ kênh chỉ định.

### Nháy trắng (bóng người trắng)
Chủ kênh tự làm ở tập 34 (giây 4,1–5,3), từ tập 35 Claude làm (chủ kênh xin ở 2s đầu video): tách dáng người bằng `pipeline/matte.py` (MODNet), bóng trắng kem `#fffcf6` thay người, **xen kẽ 3 khung thật / 3 khung trắng**, **chỉ 1 giây đầu** (2s dài quá — chủ kênh 15/12). Hook text vẫn nằm trên cùng.
- **Chỉ nháy người, không nháy đồ vật** (chủ kênh 16/12): MODNet hay tách luôn bàn, kê tay, đèn dính liền người → dùng `pipeline/matte_person.py` (MODNet × mặt nạ tóc/da/mặt/quần áo của MediaPipe selfie multiclass, Apache-2.0). Cần `pip install mediapipe`, `apt-get install -y libegl1 libgles2` và `.cache/models/selfie_multiclass.tflite` (link trong file). Không dùng SegFormer clothes (giấy phép phi thương mại). Âm: riser dâng lên trong lúc nháy + glitch lúc bắt đầu.

### Zoom giả vào chi tiết (chủ kênh, 15/12)
Khi chủ kênh giơ tay/ngón tay minh hoạ mà hình thật không đúng ý (vd tập 35 giây 42: ngón tay không thật sự cong xuống): **giữ nguyên khung hình có chủ kênh**, không cắt sang ảnh. Đặt **kính lúp nhỏ** (vòng tròn viền trắng) ngay trên móng để che móng thật, bên trong là ảnh móng chủ kênh gửi; từ đó bung ra **vòng tròn lớn** đặt cạnh mặt (không che mặt), nối bằng 2 đường nét đứt, bên trong là ảnh móng phóng to + mũi tên đỏ vẽ dần + nhãn. **Hướng móng trong ảnh phải cùng hướng ngón tay** (lật ngang ảnh nếu cần). Vòng tròn giữ tới ngay trước câu kết "Follow for more". Âm: pojo khi kính lúp hiện, quick sweep khi vòng lớn bung, creaking khi vẽ mũi tên.

### Từ nhạy cảm (chủ kênh, 15/12 — tập 36)
Từ dễ bị nền tảng đánh vi phạm (vd "bleeding"): caption viết lách bằng dấu chấm (**b.leeding**), tiếng thì **tắt giọng đúng chữ đó + beep 1 kHz** (`mute` + `beep` trong `sfx.txt`, dò biên chữ bằng năng lượng âm, không tin mốc ASR). Kiểm tra lại bằng ASR trên bản final: chữ đó không còn được nhận ra.

### Zoom nhanh vào biểu cảm (chủ kênh, 15/12 — tập 36 "game changer")
Câu chủ kênh khen biểu cảm: zoom vọt 1.12 → ~1.55 trong 0,15s, tâm ở mặt, đẩy chậm tiếp tới hết câu rồi cắt về cỡ thường; kèm chữ to + quick sweep, Deep, glitter. Dựng bằng `zoompan` (x/y tính theo từng khung) — **không dùng `scale(eval=frame)` + `crop`**: crop không cập nhật theo kích thước khung mới nên zoom lệch về góc trên trái.

### Nháy trắng nhiều lần
Chủ kênh có thể xin thêm nháy trắng giữa video (tập 36: 0–1s và 4–5s; tập 35 bản 4: 0–1s, "Hi, I'm Theresa", giây 40). Nháy phải **bắt đầu đúng ở cảnh có chủ kênh**: nếu câu bắt đầu trên cảnh chèn (tay, móng) thì dời tới điểm cắt sang cảnh người, không nháy lên bàn tay. Nhạc nền vào đúng lúc nháy lần 2 (cùng glitch), riser dâng suốt câu hook để chạm đỉnh ở đó.

### Hook text nằm SAU người (chủ kênh 16/12 — tập 35 bản 4)
Như CapCut (nhân đôi khung, khung trên xoá nền, chữ kẹp giữa): render hook riêng (`hook.html` từ `graphics.py`), cắt người màu thật bằng `pipeline/matte_person.py … cut`, ghép theo thứ tự **video → hook → người → nháy trắng → lớp chữ còn lại**. **Giữ hook ở vị trí thường (y ~280)**: chỉ đỉnh đầu/tóc che nhẹ dòng cuối — thấy hiệu ứng nhưng chữ vẫn dễ đọc (chủ kênh 16/12; hạ xuống y 380 thì bị che quá nhiều).

### Sticker SAVE (chủ kênh 16/12)
Câu "save it / save this video" → sticker trắng bo tròn, icon bookmark + chữ "SAVE" (Montserrat 800 96px), nghiêng −7°, nảy ra trên đầu lệch phải; đúng chữ "it" bookmark tô đen như vừa bấm lưu. Âm: pop lúc hiện, pojo lúc bấm.

### Câu giới thiệu tập không cần phụ đề (chủ kênh 16/12)
"Welcome back to Fix Your Foundation, episode NN: <tên bài>" đã có thẻ chữ trên đầu → **không hiện phụ đề** đoạn đó (trong `lines.txt` thay bằng `_`). "Hi, I'm Theresa" vẫn có phụ đề.

### Ảnh ví dụ mở đầu
Ảnh ví dụ đi cùng hook (như "thick ≠ strong" ở tập 33) **hiện ngay từ khung đầu**, không hiện dần.

### Handle + nút follow (chủ kênh, 06/12/2026)
- Bên trái: **nailart.bytheresa** (Open Sans 600, trắng có bóng, nhỏ). Bên phải: nút tròn trắng **"+ follow for more"** (Montserrat 700). Hai cái **đặt ngang nhau** ở **y ≈ 290** (khoảng 15% chiều cao khung), **cách mép trái/phải 120px**. Lý do: Instagram/Facebook che mép trên (giờ, pin, nút quay lại, dấu +) và cắt bớt hai mép bên (chủ kênh gửi ảnh chụp màn hình, 08/12).
- **Vùng an toàn:** không đặt chữ/nhãn quan trọng ở 15% trên cùng hay sát hai mép bên của khung.
- **Không hiện từ đầu**: chỉ hiện sau phần giới thiệu tập, khoảng 1/3–1/2 video, và giữ tới hết video.
- Font kênh: **Montserrat** và **Open Sans**. Nhãn bước (1 · 2 · 3) đặt ngay dưới hàng handle (y ~375). **Từ tập 35: chữ to gấp đôi** — Montserrat 800 100px, vòng số 130px; tên dài thì xuống 2 dòng (chủ kênh, 15/12).

## Kiểu `montage` — cảnh thao tác không lời
- **Theo đúng thứ tự tên file** (1, 2, 3 …), mỗi clip **1 đoạn 2–3 giây** (clip cuối/thành phẩm được 3s). *(Chủ kênh yêu cầu, 07/11/2026.)*
- **Chọn khung đẹp nhất** mỗi clip: chấm điểm độ nét + độ rung (xem `dung-video` bước 3b), rồi xem contact sheet để chốt: thấy rõ móng/sản phẩm, tay không che, máy đứng yên, không lúc đang chuyển động mạnh.
- Cắt thẳng (hard cut), không hiệu ứng chuyển cảnh.
- Tiếng: `ambient` (giữ tiếng nền, giảm còn 60%, không nâng âm lượng) — chủ kênh thường lồng nhạc khi đăng.

## Sound FX (chủ kênh, 15/12/2026)
Thư mục Drive **"sound fx"** (`1u6WaekfjwzAa_OOq7iJdo_uQKpxpvdfL`, đã chia sẻ link) → tải về `work/_sfx/`. Ghi từng điểm vào `projects/<slug>/sfx.txt`, trộn bằng `mix_sfx.py` (mẫu: tập 34).
- **Luôn mở đầu** bằng `layer riser` / `layers rising` hoặc một tiếng động thật lớn (tập 34: riser dâng lên đúng lúc nháy trắng).
- Chữ "Fix Your Foundation" đổi font → **35mm film**, chữ chốt lại → **pop**.
- **whoosh = fuwa** (fuwa-softwind): ảnh/thẻ/bản vẽ bật ra, vòng tròn highlight được vẽ.
- Gợi ý thêm: handle + follow hiện → `follow like notification ding`; chữ to → `quick sweep`; vật nứt/vỡ → `brokenglass`; uốn cong → `creaking`; punch-in nhấn mạnh → `Deep`; câu chốt tích cực → `glitter`.
- **Mức âm lượng chuẩn (chủ kênh duyệt, tập 34 bản 4, 15/12)** — giọng −14 LUFS, mức FX tính theo dB so với file gốc:
  `quick sweep` −6 · `fuwa` −6 · `creaking` 0 · `pojo` −4 · `Deep` −9 · `pop` −6 · `35mm film` −8 · `layer riser` −14 · `glitch` −12 · `follow ding` −12 · `brokenglass` −15 · `glitter` −15.
  Chủ kênh chê tiếng nhỏ quá ở bản 3 (whoosh/sweep −12, Deep −15) → **không được để FX nhỏ hơn mức này**. FX mới chưa có trong danh sách: lấy mức của tiếng cùng loại. Chặn đỉnh bằng alimiter.
- **Mức FX hiện hành (tập 35 bản 2, chủ kênh 15/12: "vẫn bé, tăng gấp đôi")** = mọi FX +6 dB so với tập 34 bản 4: quick sweep +6 · fuwa +6 · creaking +12 · pojo +8 · Deep +3 · pop 0 · 35mm film −2 · layer riser −8 · glitch −6 · follow ding −6 · glitter −9 dB. Nhãn bước: fuwa + pop cùng lúc để gây chú ý.
- **Nhạc nền**: thư mục Drive "backgroundmusic" → `work/_music/bg.mp3` (bài ~99 BPM, đoạn sôi động từ giây 38,5). **Không được nhỏ quá**: tập 35 đặt −11 dB (≈ −22 LUFS, thấp hơn giọng −14 LUFS khoảng 8 dB), không ducking. Cho nhạc vào **đúng một phách mạnh** của bài, ở chỗ chuyển cảnh hợp nhịp (tập 35: hết nháy trắng 2,1s), nhỏ dần 1,8s cuối. Chờ chủ kênh duyệt mức này.
- Trộn bằng `pipeline/mix_audio.py` + `projects/<slug>/sfx.txt` (dòng `music:bg` cho nhạc).
- **Khớp thời điểm (chủ kênh 16/12: "whoosh, fuwa hay bị hơi chậm")**: ghi trong `sfx.txt` đúng giây hình xuất hiện; `mix_audio.py` tự đẩy sớm theo bảng `LEAD` (độ trễ từ đầu file tới đỉnh tiếng: fuwa 0,18 · quick sweep 0,19 · pojo 0,10 · pop 0,06 · Deep 0,36 · follow ding 0,08 · glitter 0,04 · creaking 0,09s). Tiếng mới: đo độ trễ rồi thêm vào bảng, không tự cộng/trừ tay.

## Âm thanh (`audio: voice`)
highpass 80Hz → khử ồn → compressor → loudnorm −14 LUFS. Mỗi điểm cắt có fade 12ms để không "tạch".

## Video xoay vòng (ý tưởng để dành — chủ kênh 29/12/2026)
Câu cuối bỏ lửng, nối thẳng vào câu hook ở đầu video (vd "…Because these are the" ↻ "five rules every nail tech has to remember…") để người xem xem sang vòng 2 mà không nhận ra. Chủ kênh thích nhưng **để cho lần sau** (tập 40 kết bình thường). Khi dùng: quay câu cuối + hook liền 1 take cùng góc máy rồi cắt đôi; không nháy trắng giây đầu, không fade/màn kết cuối, nhạc không fade; CTA đặt trước câu nối.

## Mở đầu: cắt đoạn đắt nhất lên đầu, và luân phiên kiểu mở (chủ kênh, 29/12/2026)
Lấy đoạn **kịch tính nhất / gây tò mò nhất / buồn cười nhất** trong video đặt lên đầu. **Không phải video nào cũng làm vậy**: các video phải mở đầu khác nhau để người xem không chán.

| Mã | Kiểu mở | Cách dựng | Hợp với |
|---|---|---|---|
| `kich-tinh` | Cắt cảnh cao trào lên đầu | 1,5–2,5s, dừng hình **ngay trước** khi có kết quả, rồi quay về đầu | cắt da, máy trượt |
| `to-mo` | Cắt cảnh chưa hiểu chuyện gì | 1,5–2,5s, giấu câu trả lời tới gần cuối | mẹo lạ, cảnh lạ |
| `buon-cuoi` | Cắt cảnh hỏng / mặt chủ kênh phản ứng | 1–2s, cắt sớm, không giải thích | sơn tràn, tập vụng |
| `loi-sai` | Cận lỗi sai có ❌ | 1–2s, chủ kênh nói đè luôn | dũa, sơn |
| `do` | Câu đố / so 2 thứ | hiện 2 lựa chọn, trả lời sau 5–10s | dụng cụ, da sống/chết |
| `canh-la` | Đạo cụ hoặc hành động lạ | 1 hành động lớn, tiếng thật to | dụng cụ |
| `dong-ho` | Đồng hồ đang chạy | đồng hồ trong khung từ giây 0 | bài tập, làm cả bộ |
| `ket-qua` | Khoe trước/sau rồi mới dạy | ảnh sau, ảnh trước, quay lại từ đầu | mốc tiến bộ |
| `thoa-man` | Cận cảnh thoả mãn, chỉ tiếng thật | 2s không lời, không nhạc | máy, dũa |
| `noi-thang` | Chủ kênh nói thẳng 1 câu gây sốc | như Fix Your Foundation | vệ sinh, quan điểm |

Quy tắc:
- 2 tập liền nhau không cùng kiểu. Ba kiểu cắt cảnh lên đầu (`kich-tinh`, `to-mo`, `buon-cuoi`) dùng khoảng 1/3 số tập và không đứng cạnh nhau.
- Cảnh đưa lên đầu phải **có thật trong video** và được giải đáp ở phần sau; không dàn dựng tai nạn trên người thật (dùng tay giả, móng giả).
- Khi gặp lại cảnh đó ở giữa video: đổi cỡ cảnh hoặc chạy tiếp từ chỗ đã dừng, không phát lại y nguyên.
- Hook text vẫn phải khớp câu nói mở đầu, và hợp với cảnh đang chiếu.
- Chọn cảnh: xem hết clip, ghi 3 ứng viên (giây, vì sao), hỏi chủ kênh nếu phân vân. Dựng: thêm dòng clip đó lên đầu `edl.txt`. Ghi kiểu đã dùng vào `project.json` → `"mo_dau"` và đối chiếu với tập trước.
