provider yaircs {
    probe process_user_data_entry(int client_fd, const char* msg);
    probe process_user_data_exit();
};