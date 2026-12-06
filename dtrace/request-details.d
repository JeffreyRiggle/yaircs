dtrace:::BEGIN {
    processed = 0;
}

yaircs*:::process_user_data_entry 
{
    printf("%s(%d, \"%s\")\n", probefunc, arg0, copyinstr(arg1));
    self->ts = timestamp;
}

yaircs*:::process_user_data_exit 
/self->ts/ 
{
    printf("%d nsecs\n", timestamp - self->ts);
    @avg_ns[execname] = avg(timestamp - self->ts);
	self->ts = 0;
    processed++;
}

dtrace:::END {
    printf("Total messages processed: %d", processed);
    printa("Average time: %@d ns\n", @avg_ns);
}