The migration ran clean on the second attempt.

The offset math was wrong by one byte, so the parser walked off the end of the
buffer​ and returned an empty row instead of raising. That took an afternoon.
