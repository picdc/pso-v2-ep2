# Phase 156 (pso-v2-ep2, docs/dc/258-patch-progression.md). Written by tools/dc/progress156.py: do not edit.
# Online progression kept offline: when THIS client sets a progression quest flag online (bosses, areas,
# Dark Falz; 18 flags), the flag is also written in the saved character (char_file_part2 + 0x44), with its
# offline equivalent (0x17->0x18, 0x20->0x21, 0x2A->0x30). Same code as ext/progress155 (docs/dc/257).
#
# Content: our loader (tools/dc/newserv_patch.py, LOADER), its data block, then the code.
#   guard     8C2F91EC must be 00070075 (entry 0x75 of the subcommand table), else returns 2
#   hook      8C2F91F0: 8C1A75E4 (sub6x75_handler) -> 8C296F94 (ext155_sub6x75), written last;
#             any other value (extension, other patch) returns 3 and nothing is written
#   code      8C296E00..8C297024 (548 bytes), free zone of the executable;
#             every word must be zero or already ours, else returns 4; data cache written back (ocbwb)
#   returns 1 when applied or already applied (idempotent: newserv sends it at each connection)
# Version: 2OEF only (US v2 and its Enhancement Pack; other versions: addresses not known).

.meta visibility="all"
.meta name="Online progress"
.meta description="Keeps bosses and\nareas cleared\nonline for\noffline play"
.meta show_return_value

.versions 2OEF

entry_ptr:
reloc0:
  .data     start
start:
  .binary   18C703677661766312622033248B7661
  .binary   7663766512622033018920351E8B7664
  .binary   7666047700E0623007894E0228220289
  .binary   7E032033148BF6AF047000E062300389
  .binary   7E022604FAAF04704C36B30420746234
  .binary   FB8B52210B0001E00B0002E00B0003E0
  .binary   0B0004E0EC912F8C75000700F0912F8C
  .binary   E4751A8C946F298C006E298C24020000
  .binary   00000000436014880B894363EA7301E1
  .binary   323106891E88048920880289D7700231
  .binary   018B0B0001E02CE00334048B30E04330
  .binary   018B0B00136032E00334048B37E04330
  .binary   018B0B0001E00B0000E0090043601788
  .binary   018B0B0018E02088018B0B0021E02A88
  .binary   018B0B0030E0FFE00B00090011452B8B
  .binary   16D00735018B0B0009001144248B04E0
  .binary   0334018B0B00090011D0026668261B89
  .binary   0175536007E11D4421454474214507C9
  .binary   214515400A8F4C365C36606308E10831
  .binary   01E03C631D400B230B003026FF765C36
  .binary   60600C6001CB00260B000900FF030000
  .binary   E4C44E8CE62FD62F436E224F28D00260
  .binary   0820488927D00B4009001088438B26D0
  .binary   026008203F8B25D00B40090008203A8B
  .binary   E36014880B8916880989178807891E88
  .binary   058920880389298801892A88018B11A0
  .binary   01E02CE0033E048B30E0E330018B09A0
  .binary   01E032E0033E048B37E0E330018B01A0
  .binary   01E000E00820168911D0E365026D11D0
  .binary   0B40D364E3601788018B09A018E52088
  .binary   018B05A021E52A88018B01A030E5FFE5
  .binary   08D00B40D364264FF66D0B00F66E0000
  .binary   C832478C5CC2018C407F528CA4B2028C
  .binary   C00E488C686E298CE62FD62F224F436D
  .binary   18D00B400900D3850D600820258B16D1
  .binary   D28512611821208D0D6E14D00B400900
  .binary   10881A8B12D002600820168B11D00B40
  .binary   09000820118B10D00B40E36408200C89
  .binary   0ED0E365026D0ED00B40D3640DD00B40
  .binary   E36403650AD00B40D364264FF66D0B00
  .binary   F66E0000E4751A8CC832478C5CC2018C
  .binary   407F528CA4B2028C006E298CC00E488C
  .binary   686E298C486E298C
