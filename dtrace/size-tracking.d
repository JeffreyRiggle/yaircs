dtrace:::BEGIN {
    max_channels = 0;
    max_users = 0;
}

yaircs*:::channel_created  {
    max_channels = arg0 > max_channels ? arg0 : max_channels;
    printf("Channels after create %d\n", arg0);
}

yaircs*:::channel_removed {
    printf("Channels after remove %d\n", arg0);
}

yaircs*:::user_connected  {
    max_users = arg0 > max_channels ? arg0 : max_channels;
    printf("Users after create %d\n", arg0);
}

yaircs*:::user_disconnected {
    printf("Users after remove %d\n", arg0);
}

dtrace:::END {
    printf("Max channels seen: %d, Max users seen: %d", max_channels, max_users);
}