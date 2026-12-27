import pya

pad_gds = "/home/niranjan-r/PDK/SCL_0.8 µm PDK/SCL_CP8D_PDK_v1/PadFrame_cp8d/Padframe_database/pad_frame_gds/frame2mmx2mm.gds"
iopad_gds = "/home/niranjan-r/PDK/SCL_0.8 µm PDK/SCL_CP8D_PDK_v1/PadFrame_cp8d/Padframe_database/klayout/gds/io_pad_cp8d.gds"
sn_gds = "/home/niranjan-r/Downloads/OS0400.gds"
base_dir = "/home/niranjan-r/PDK/SCL_0.8 µm PDK/SCL_CP8D_PDK_v1/digital_cp8d/my_dtech_cp8d/Open_Source_SCL_0.8micron_PDK_digital/open_source_scl_cp8d/open_pdks/scl_cp8d/libs.ref/digital_cp8d/project_scl_cp8d/sample_project_files_cp8d"
core_gds = f"{base_dir}/5_klayout/lvs_drc/counter_4bit.gds"
out_gds = f"{base_dir}/5_klayout/lvs_drc/counter_4bit_tapeout.gds"
out_os_gds = f"{base_dir}/5_klayout/lvs_drc/OS0400.gds"
out_flat_gds = f"{base_dir}/5_klayout/lvs_drc/counter_4bit_tapeout_flat.gds"
out_counter_gds = f"{base_dir}/5_klayout/lvs_drc/counter.gds"
out_os_flat_gds = f"{base_dir}/5_klayout/lvs_drc/OS0400_flat.gds"

# Start with a clean empty Layout so no KLayout Library proxy metadata is carried over!
# Top cell name MUST match exact case-sensitive silicon number: OS0400
ly = pya.Layout()
ly.dbu = 0.001
top = ly.create_cell("OS0400")

ly_pf = pya.Layout()
ly_pf.read(pad_gds)
pf_top = ly_pf.cell("frame2mmx2mm")

ly_io = pya.Layout()
ly_io.read(iopad_gds)

ly_sn = pya.Layout()
ly_sn.read(sn_gds)

ly_core = pya.Layout()
ly_core.read(core_gds)

local_cells = {}
def get_local_cell(name, src_layout, src_cell_name=None):
    if name in local_cells:
        return local_cells[name]
    sc = src_layout.cell(src_cell_name or name)
    dst = ly.create_cell(name)
    dst.copy_tree(sc)
    local_cells[name] = dst
    return dst

for li in ly_pf.layer_indices():
    info = ly_pf.get_info(li)
    dst_li = ly.layer(info)
    for s in pf_top.shapes(li).each():
        if info.layer == 10 and info.datatype == 7 and s.is_text() and s.text.string.endswith("_OUT"):
            continue
        top.shapes(dst_li).insert(s)

replace_indices = {0, 3, 5, 8, 14}
for idx, inst in enumerate(pf_top.each_inst()):
    cname = inst.cell.name
    if idx in replace_indices:
        assert cname == "ASPAD00"
        dst_cell = get_local_cell("OTPD01", ly_io)
    elif ly_io.cell(cname) is not None:
        dst_cell = get_local_cell(cname, ly_io)
    else:
        clean_name = cname.split("$")[0]
        dst_cell = get_local_cell(clean_name, ly_pf, cname)
    top.insert(pya.CellInstArray(dst_cell.cell_index(), inst.trans))

# Place counter_4bit core at (500, 500) um
core_dst = get_local_cell("counter_4bit", ly_core)
top.insert(pya.CellInstArray(core_dst.cell_index(), pya.Trans(pya.Point(500000, 500000))))

# Place Silicon Number OS0400_SN (270 x 60 um) near OS_SCL_logo (225,60;275,125) at (60, 140) um
sn_dst = get_local_cell("OS0400_SN", ly_sn)
top.insert(pya.CellInstArray(sn_dst.cell_index(), pya.Trans(pya.Point(60000, 140000))))

m1 = ly.layer(8, 0)
m2 = ly.layer(10, 0)
via = ly.layer(9, 0)

def um_box(x1, y1, x2, y2):
    lx1, lx2 = sorted([round(x1 * 1000), round(x2 * 1000)])
    ly1, ly2 = sorted([round(y1 * 1000), round(y2 * 1000)])
    return pya.Box(lx1, ly1, lx2, ly2)

def add_m1(x1, y1, x2, y2):
    top.shapes(m1).insert(um_box(x1, y1, x2, y2))

def add_m2(x1, y1, x2, y2):
    top.shapes(m2).insert(um_box(x1, y1, x2, y2))

def add_via(cx, cy, pad_half=2.0):
    top.shapes(via).insert(um_box(cx - 0.75, cy - 0.75, cx + 0.75, cy + 0.75))
    add_m1(cx - pad_half, cy - pad_half, cx + pad_half, cy + pad_half)
    add_m2(cx - pad_half, cy - pad_half, cx + pad_half, cy + pad_half)

def add_via_array(x1, y1, x2, y2, pitch=4.0):
    x = x1 + 2.0
    while x <= x2 - 2.0 + 1e-6:
        y = y1 + 2.0
        while y <= y2 - 2.0 + 1e-6:
            top.shapes(via).insert(um_box(x - 0.75, y - 0.75, x + 0.75, y + 0.75))
            y += pitch
        x += pitch

def route_h_m1(x1, x2, y, w=3.0):
    add_m1(min(x1, x2) - w/2, y - w/2, max(x1, x2) + w/2, y + w/2)

def route_v_m2(x, y1, y2, w=3.0):
    add_m2(x - w/2, min(y1, y2) - w/2, x + w/2, max(y1, y2) + w/2)

# 1. VDD straps: direct Metal1 connection from padframe M1[0] ring to core South VDD Metal1 ring
add_m1(304.9, 559.1, 565.0, 589.1)
add_m1(1430.0, 559.1, 1695.1, 589.1)

# 2. GROUND straps: PVSS01 Metal2 port -> via array in empty channel -> Metal1 into core GROUND Metal1 ring
add_m2(1640.0, 765.0, 1705.0, 815.0)
add_m1(1640.0, 765.0, 1690.0, 815.0)
add_via_array(1644.0, 768.0, 1686.0, 812.0, pitch=4.0)
add_m1(1640.0, 592.1, 1690.0, 765.0)
add_m1(1400.0, 592.1, 1640.0, 622.1)

add_m2(295.0, 1115.0, 360.0, 1165.0)
add_m1(310.0, 1115.0, 360.0, 1165.0)
add_via_array(314.0, 1118.0, 356.0, 1162.0, pitch=4.0)
add_m1(310.0, 1165.0, 360.0, 1396.55)
add_m1(360.0, 1366.55, 600.0, 1396.55)

# 3. Signal Routes (core placed at (500, 500), PL_TARGET_DENSITY=0.2)
# clk: core West (500.85, 866.3) M1 -> [15] SPAD00 OUT1 (x<=304.9, y=519.35..521.85) M2
add_m1(458.5, 865.45, 501.7, 867.15)
add_via(460.0, 866.3)
route_v_m2(460.0, 520.6, 866.3)
add_via(460.0, 520.6)
route_h_m1(320.0, 460.0, 520.6)
add_via(320.0, 520.6)
add_m2(298.0, 519.35, 322.0, 521.85)

# up_dn: core West (500.85, 910.7) M1 -> [11] SPAD00 OUT1 (x>=1695.1, y=1434.9..1437.4) M2
add_m1(398.5, 909.85, 501.7, 911.55)
add_via(400.0, 910.7)
route_v_m2(400.0, 910.7, 1580.0)
add_via(400.0, 1580.0)
route_h_m1(400.0, 1660.0, 1580.0)
add_via(1660.0, 1580.0)
route_v_m2(1660.0, 1436.15, 1580.0)
add_via(1660.0, 1436.15)
route_h_m1(1660.0, 1685.0, 1436.15)
add_via(1685.0, 1436.15)
add_m2(1683.0, 1434.9, 1702.0, 1437.4)

# q[1]: core West (500.85, 1051.3) M1 -> [8] OTPD01 IN1 (x=869.35..875.15, y>=1695.1) M2
add_m1(438.5, 1050.45, 501.7, 1052.15)
add_via(440.0, 1051.3)
route_v_m2(440.0, 1051.3, 1620.0)
add_via(440.0, 1620.0)
route_h_m1(440.0, 872.25, 1620.0)
add_via(872.25, 1620.0)
add_m2(869.35, 1618.0, 875.15, 1702.0)

# q[0]: core West (500.85, 1058.7) M1 -> [0] OTPD01 IN1 (x<=304.9, y=1431.6..1437.4) M2
add_m1(478.5, 1057.85, 501.7, 1059.55)
add_via(480.0, 1058.7)
route_v_m2(480.0, 1058.7, 1434.5)
add_via(480.0, 1434.5)
route_h_m1(320.0, 480.0, 1434.5)
add_via(320.0, 1434.5)
add_m2(298.0, 1431.6, 322.0, 1437.4)

# en: core West (500.85, 1066.1) M1 -> [9] SPAD00 OUT1 (x=1219.35..1221.85, y>=1695.1) M2
add_m1(418.5, 1065.25, 501.7, 1066.95)
add_via(420.0, 1066.1)
route_v_m2(420.0, 1066.1, 1600.0)
add_via(420.0, 1600.0)
route_h_m1(420.0, 1220.6, 1600.0)
add_via(1220.6, 1600.0)
add_m2(1219.35, 1598.0, 1221.85, 1702.0)

# rst_n: core South (712.55, 501.0) M2 -> [7] SPAD00 OUT1 (x=519.35..521.85, y>=1695.1) M2
add_m2(711.55, 478.5, 713.55, 502.0)
add_via(712.55, 480.0)
route_h_m1(380.0, 712.55, 480.0)
add_via(380.0, 480.0)
route_v_m2(380.0, 480.0, 1640.0)
add_via(380.0, 1640.0)
route_h_m1(380.0, 520.6, 1640.0)
add_via(520.6, 1640.0)
add_m2(519.35, 1638.0, 521.85, 1702.0)

# q[2]: core South (720.35, 501.0) M2 -> [3] OTPD01 IN1 (x=519.35..525.15, y<=304.9) M2
add_m2(719.35, 438.5, 721.35, 502.0)
add_via(720.35, 440.0)
route_h_m1(522.25, 720.35, 440.0)
add_via(522.25, 440.0)
add_m2(519.35, 298.0, 525.15, 442.0)

# tc: core South (728.15, 501.0) M2 -> [14] OTPD01 IN1 (x>=1695.1, y=519.35..525.15) M2
add_m2(727.15, 458.5, 729.15, 502.0)
add_via(728.15, 460.0)
route_h_m1(728.15, 1660.0, 460.0)
add_via(1660.0, 460.0)
route_v_m2(1660.0, 460.0, 522.25)
add_via(1660.0, 522.25)
route_h_m1(1660.0, 1685.0, 522.25)
add_via(1685.0, 522.25)
add_m2(1683.0, 519.35, 1702.0, 525.15)

# q[3]: core South (767.15, 501.0) M2 -> [5] OTPD01 IN1 (x=1219.35..1225.15, y<=304.9) M2
add_m2(766.15, 438.5, 768.15, 502.0)
add_via(767.15, 440.0)
route_h_m1(767.15, 1222.25, 440.0)
add_via(1222.25, 440.0)
add_m2(1219.35, 298.0, 1225.15, 442.0)

# Write hierarchical GDS (top cell = OS0400)
ly.write(out_gds)
ly.write(out_os_gds)
print("Wrote hierarchical tapeout GDS:", out_os_gds, "and", out_gds)

# Also write flattened self-contained GDS (top cell = OS0400, immediately visible at Levels 0..1)
top.flatten(True)
ly.write(out_flat_gds)
ly.write(out_counter_gds)
ly.write(out_os_flat_gds)
print("Wrote flattened GDS:", out_os_flat_gds, out_flat_gds, "and", out_counter_gds)
