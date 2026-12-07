#pragma D option quiet
pid$target:yaircs:process_*:entry {
    self->ts[probefunc] = timestamp;
}

pid$target:yaircs:process_*:return
/self->ts[probefunc]/ {
    this->elapsed = timestamp - self->ts[probefunc];

    @calls[probefunc] = count();
    @avg_ns[probefunc] = avg(this->elapsed);
    @max_ns[probefunc] = max(this->elapsed);

    self->ts[probefunc] = 0;
}

dtrace:::END {
    printa("%-32s %@12d %@12d %@12d\n",
        @calls, @avg_ns, @max_ns);
}