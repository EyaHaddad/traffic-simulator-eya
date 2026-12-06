# cython: boundscheck=False, wraparound=False


cpdef double average_speed(double[:] values) noexcept:
    cdef Py_ssize_t index
    cdef Py_ssize_t count = values.shape[0]
    cdef double total = 0.0

    if count == 0:
        return 0.0

    for index in range(count):
        total += values[index]
    return total / count
