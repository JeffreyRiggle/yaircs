provider yaircs {
    probe process_user_data_entry(int client_fd, const char* msg);
    probe process_user_data_exit();
    probe channel_created(int total_channels);
    probe channel_removed(int total_channles);
    probe user_connected(int total_channels);
    probe user_disconnected(int total_channles);
};