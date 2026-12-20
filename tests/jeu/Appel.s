# Test tool of pso-v2-ep2 (tests/jeu/pilote.py, appel): calls fn(a, b, c) of the game, returns r0.
# Never installed on a real server.
.meta name="Appel"
.meta description="Test"
.meta show_return_value

.versions 2OEF

entry_ptr:
reloc0:
  .data   start
start:
  sts.l   -[r15], pr
  mov.l   r0, [fn]
  cmpeq   r0, 0       # sent at login without arguments: nothing to call
  bt      done
  mov.l   r4, [a]
  mov.l   r5, [b]
  mov.l   r6, [c]
  calls   [r0]
  nop
done:
  lds.l   pr, [r15]+
  rets
  nop
  .align  4
fn:
  .data   0
a:
  .data   0
b:
  .data   0
c:
  .data   0
