"""Cốt truyện mở đầu và toàn bộ lời thoại / tên NPC từng màn."""

from dacvu.config.waves import *
from dacvu.config.player_stats import *


# ---- CỐT TRUYỆN: hiện ra khi bấm "Bắt đầu" (cậu sửa chữ ở đây). Cột trái 3 đoạn đầu, cột phải các đoạn còn lại.
STORY_TITLE = "ĐẶC VỤ BÓNG ĐÊM"

STORY_SUB = ""       # dòng phụ dưới tiêu đề cốt truyện (để trống = không hiện)

STORY_PARTS = [
    ("I. Nhiệm Vụ Tối Mật",
     "Một thế lực bí ẩn dựng căn cứ ngầm, tạo ra đội quân quái vật để chiếm lấy thành phố. Không ai dám đối đầu."),
    ("II. Khu Nhà Máy",
     "Cửa ngõ của căn cứ. Quân canh tuần tra khắp nơi, còn tên chỉ huy đứng chờ sau cơn báo động đỏ."),
    ("III. Hầm Kho",
     "Nơi cất giữ vũ khí và những thứ kỳ lạ. Chuột, dơi và rương quái phục sẵn, khối đá khổng lồ canh giữ lối xuống."),
    ("IV. Lò Năng Lượng",
     "Trái tim của căn cứ. Phá hủy nó, kẻ địch sẽ mất sức mạnh, nhưng con quái vật cuối cùng đang ngủ ở đó."),
    ("V. Đặc Vụ Bóng Đêm",
     "Cậu là người duy nhất thoát khỏi lưới của chúng. Hãy đi trong bóng tối, hạ từng chỉ huy và kết thúc kế hoạch này."),
]

STORY_END = "Màn đêm đã buông. Căn cứ đang chờ cậu."

NPC_LINES = [
    # Màn 1 - Liên lạc viên: điềm đạm, như người hướng dẫn nhiệm vụ
    ["Đặc vụ Bóng Đêm, cuối cùng cậu cũng tới. Tôi lo liên lạc, còn lại là việc của cậu.",
     "Khu nhà máy là cửa ngõ của căn cứ. Hạ chỉ huy ở đây thì mới đi sâu hơn được.",
     f"Chúng tấn công ba đợt: diệt {WAVE1_KILLS[0]} quân canh, trụ vững {int(WAVE2_TIME[0])} giây trước cụm quái, "
     "rồi hạ tên tinh anh.",
     "Xong đợt ba, báo động đỏ sẽ nổ ra và chỉ huy lộ diện. Chuẩn bị tinh thần nhé.",
     f"J đánh nhanh, K đánh chậm, L bắn chưởng. Mỗi phát chưởng tốn {MANA_SHOT} MP, đừng bắn phí.",
     "Quái rơi vàng và vật phẩm, nhớ nhặt. Bấm B vào cửa hàng để mua đồ hay nâng cấp. Chúc may mắn!"],
    # Màn 2 - Thủ kho: cộc cằn nhưng tốt bụng, hay nói đùa
    ["Hừ, lại thêm một đặc vụ mò xuống kho của ta. Thôi vào đi, nhưng đừng làm đổ hàng.",
     "Hầm này toàn thứ lạ. Thấy rương nào tự nhiên há miệng thì đừng ngạc nhiên, đó là rương quái đấy.",
     "Chuột cống chạy rất nhanh, dơi thì bay vòng quanh. Đừng đứng yên một chỗ, nhất là ở đợt hai.",
     "Cự Thạch Khôi, tên chỉ huy hầm kho, là một khối đá khổng lồ. Hắn đấm, ném cả cánh tay, còn tia laze thì đau lắm.",
     "Thấy hắn nạp ánh sáng là chuẩn bị né ngay. Cần gì cứ bấm B, hàng của ta không thiếu thứ gì."],
    # Màn 3 - Kỹ sư lò năng lượng: gấp gáp, nói nhanh
    ["Cuối cùng cũng có người tới! Tôi là kỹ sư lò năng lượng, còn đây là hang ổ cuối cùng của chúng.",
     "Chúng biến cái lò này thành xưởng đẻ quân. Quỷ cánh xanh và nữ quỷ rìu rất đông, đừng để bị vây.",
     "Tên chỉ huy ở đây chém rất rộng, hay lao thẳng vào người, và bị thương nặng là gọi thêm quân.",
     "Đây là chặng cuối rồi. Hạ hắn, lò được cứu và nhiệm vụ coi như hoàn thành. Cậu làm được mà!"],
]

NPC_NAME = "Liên lạc viên"
NPC_NAMES = ["Liên lạc viên", "Thủ kho", "Kỹ sư lò năng lượng"]   # tên NPC của từng map (map 1, 2, 3)
