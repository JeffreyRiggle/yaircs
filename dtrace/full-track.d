#pragma D option quiet
dtrace:::BEGIN {
    max_channels = 0;
    max_users = 0;
}

pid$target:yaircs:process_*:entry {
    self->ts[probefunc] = timestamp;
}

pid$target:yaircs:send_response_to_user:entry {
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

pid$target:yaircs:send_response_to_user:return
/self->ts[probefunc]/ {
    this->elapsed = timestamp - self->ts[probefunc];

    @calls[probefunc] = count();
    @avg_ns[probefunc] = avg(this->elapsed);
    @max_ns[probefunc] = max(this->elapsed);

    self->ts[probefunc] = 0;
}

yaircs*:::channel_created  {
    max_channels = arg0 > max_channels ? arg0 : max_channels;
}

yaircs*:::user_connected  {
    max_users = arg0 > max_users ? arg0 : max_users;
}

dtrace:::END {
    printf("---------RUN OVER---------\n");
    printa("%-32s %@12d %@12d %@12d\n",
        @calls, @avg_ns, @max_ns);
    printf("Max users: %d, Max channels: %d\n", max_users, max_channels);
}