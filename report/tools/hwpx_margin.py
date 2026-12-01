# 워드에서 넘어온 본문 구역의 여백·머리말·꼬리말 간격을 학교 양식(첫 구역)과 똑같이 맞춘다.
# 워드와 한글은 머리말 영역을 재는 방식이 달라, 그대로 두면 위 15·머리말 5·꼬리말 0mm로 들어온다.
# 사용: python hwpx_margin.py <입력.hwpx> <출력.hwpx>
import sys, re, zipfile
src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
names = sorted(n for n in zin.namelist() if re.fullmatch(r"Contents/section\d+\.xml", n))
first = zin.read(names[0]).decode("utf-8")
tpl = re.search(r"<hp:margin [^>]*/>", first).group(0)   # 양식의 여백(위20·아래15·좌우25·머리말15·꼬리말15mm)
out = {}
for n in names[1:]:
    x = zin.read(n).decode("utf-8")
    x2, k = re.subn(r"<hp:margin [^>]*/>", tpl, x, count=1)
    assert k == 1, n
    out[n] = x2.encode("utf-8")
zout = zipfile.ZipFile(dst, "w")
for item in zin.infolist():
    zout.writestr(item, out.get(item.filename, zin.read(item.filename)), compress_type=item.compress_type)
zout.close()
print("여백을 양식과 같게:", tpl)
