/* shortcut: stand-ins for the four musl internals libq_stdio.a leaves undefined (bead filed); none is
 * reached by the experiments. Remove when the lowered libc links on its own. */
#include <stdlib.h>
long __cq_syscall(long n, ...) { (void)n; return -1; }
void __libc_free(void *p) { free(p); }
void *__libc_realloc(void *p, size_t n) { return realloc(p, n); }
char *__randname(char *t) { return t; }
/* wcswcs: in bundle/roots/string.roots, but macOS's C library has no such symbol for the lowered library's clone table
 * to point at; the X/Open name of wcsstr. */
#include <wchar.h>
wchar_t *wcswcs(const wchar_t *h, const wchar_t *n) { return wcsstr(h, n); }
