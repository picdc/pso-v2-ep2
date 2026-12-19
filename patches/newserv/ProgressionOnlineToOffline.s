# Phase 156 (pso-v2-ep2, docs/dc/258-patch-progression.md). Written by tools/dc/progress156.py: do not edit.
# Online progression kept offline: when THIS client sets a progression quest flag online (bosses, areas,
# Dark Falz; 19 flags), the flag is also written in the saved character (char_file_part2 + 0x44), with its
# offline equivalent (0x17->0x18, 0x20->0x21, 0x2A->0x30). Same code as ext/progress155 (docs/dc/257).
#
# Content: our loader (tools/dc/newserv_patch.py, LOADER), its data block, then the code.
#   guard     8C2F91EC must be 00070075 (entry 0x75 of the subcommand table), else returns 2
#   hook      8C2F91F0: 8C1A75E4 (sub6x75_handler) -> 8C296F60 (ext155_sub6x75), written last;
#             any other value (extension, other patch) returns 3 and nothing is written
#   code      8C296E00..8C296FF0 (496 bytes), free zone of the executable;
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
  .binary   E4751A8C606F298C006E298CF0010000
  .binary   000000004360148808894363EA7301E1
  .binary   323103891E8801892088018B0B0001E0
  .binary   28E00334048B2AE04330018B0B001360
  .binary   2CE00334048B30E04330018B0B0001E0
  .binary   32E00334048B37E04330018B0B0001E0
  .binary   0B0000E043601788018B0B0018E02088
  .binary   018B0B0021E02A88018B0B0030E0FFE0
  .binary   0B00090011452B8B16D00735018B0B00
  .binary   09001144248B04E00334018B0B000900
  .binary   11D0026668261B890175536007E11D44
  .binary   21454474214507C9214515400A8F4C36
  .binary   5C36606308E1083101E03C631D400B23
  .binary   0B003026FF765C3660600C6001CB0026
  .binary   0B000900FF030000E4C44E8CE62FD62F
  .binary   436E224F18D002600820298917D00B40
  .binary   09001088248B16D002600820208B15D0
  .binary   0B40090008201B8B13D00B40E3640820
  .binary   168912D0E365026D11D00B40D364E360
  .binary   1788018B09A018E52088018B05A021E5
  .binary   2A88018B01A030E5FFE509D00B40D364
  .binary   264FF66D0B00F66EC832478C5CC2018C
  .binary   407F528CA4B2028C006E298CC00E488C
  .binary   706E298CE62FD62F224F436D18D00B40
  .binary   0900D3850D600820258B16D1D2851261
  .binary   1821208D0D6E14D00B40090010881A8B
  .binary   12D002600820168B11D00B4009000820
  .binary   118B10D00B40E36408200C890ED0E365
  .binary   026D0ED00B40D3640DD00B40E3640365
  .binary   0AD00B40D364264FF66D0B00F66E0000
  .binary   E4751A8CC832478C5CC2018C407F528C
  .binary   A4B2028C006E298CC00E488C706E298C
  .binary   506E298C
