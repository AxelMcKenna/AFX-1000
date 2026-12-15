// Bare-metal newlib hooks. Only the single foreground thread may use malloc.
// The audio engine has a separate fixed arena in external SDRAM.
#include <cerrno>
#include <cstddef>
#include <cstdint>
#include <sys/stat.h>
#include <sys/unistd.h>
#include <signal.h>

// The pinned newlib _xxx_r wrappers clear and read the global errno symbol,
// then copy it to the caller's reentrancy record on failure.
#undef errno
extern "C" {
extern int errno;
extern unsigned char __c53_heap_begin[], __c53_heap_limit[];

void* _sbrk(ptrdiff_t increment) {
    static unsigned char* next = __c53_heap_begin;
    const auto base = reinterpret_cast<uintptr_t>(__c53_heap_begin);
    const auto limit = reinterpret_cast<uintptr_t>(__c53_heap_limit);
    const auto current = reinterpret_cast<uintptr_t>(next);
    // Unsigned subtraction also handles PTRDIFF_MIN without signed overflow.
    const auto delta = static_cast<uintptr_t>(increment);
    if (current < base || current > limit ||
        (increment >= 0 ? delta > limit - current : uintptr_t{0} - delta > current - base)) {
        errno = ENOMEM;
        return reinterpret_cast<void*>(UINTPTR_MAX);
    }
    auto* previous = next;
    next = reinterpret_cast<unsigned char*>(current + delta);
    return previous;
}

// The board uses FatFs directly. There are no POSIX descriptors, processes
// to signal, or OS entropy service. Never report a successful discard or
// supply predictable bytes to a caller expecting entropy.
int _close(int) { errno = EBADF; return -1; }
int _fstat(int, struct stat*) { errno = EBADF; return -1; }
int _isatty(int) { errno = EBADF; return 0; }
_off_t _lseek(int, _off_t, int) { errno = EBADF; return -1; }
_READ_WRITE_RETURN_TYPE _read(int, void*, size_t) { errno = EBADF; return -1; }
_READ_WRITE_RETURN_TYPE _write(int, const void*, size_t) { errno = EBADF; return -1; }
pid_t _getpid() { return 1; }
int _kill(pid_t, int) { errno = ENOSYS; return -1; }
int _getentropy(void*, size_t) { errno = ENOSYS; return -1; }
}
