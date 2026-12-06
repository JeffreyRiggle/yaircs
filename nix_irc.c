#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>
#include <sys/epoll.h>
#include <arpa/inet.h>
#include <netinet/in.h>
#include <fcntl.h>
#include <time.h>
#include "irc.h"
#include <errno.h>
#include "platform.h"
#include "probes.h"

void send_response_to_user(user_t* user, char* res_buffer, int message_length) {
    if (send(user->fd, res_buffer, message_length, MSG_NOSIGNAL) == -1) {
        fprintf(stderr, "failed to send %d bytes to fd %d\n", message_length, user->fd);
    }
}

char* get_address(void *addr) {
    char* client_ip = malloc(INET6_ADDRSTRLEN);
    struct sockaddr_storage *sas = addr;
    void *src;

    if (sas->ss_family == AF_INET) {
        struct sockaddr_in* sa4 = addr;
        src = &(sa4->sin_addr);
    } else if (sas->ss_family == AF_INET6) {
        struct sockaddr_in6* sa6 = addr;
        src = &(sa6->sin6_addr);
    } else {
        return NULL;
    }

    inet_ntop(sas->ss_family, src, client_ip, INET6_ADDRSTRLEN);
    return client_ip;
}

int set_nonblocking(int fd) {
    int flags = fcntl(fd, F_GETFL, 0);
    if (flags == -1) {
        return flags;
    }

    return fcntl(fd, F_SETFL, flags | O_NONBLOCK);
}

void process_event(struct epoll_event evt, int server_fd, int epoll_fd) {
    int target_fd = evt.data.fd;

    if (target_fd == server_fd) {
        struct sockaddr_in client_addr;
        socklen_t client_len = sizeof(client_addr);
        int client_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);

        if (client_fd == -1) {
            fprintf(stderr, "Failed to accept connection!\n");
            return;
        }

        int nonblocking_res = set_nonblocking(client_fd);
        if (nonblocking_res == -1) {
            fprintf(stderr, "Failed to set client connection to nonblocking, terminating connection");
            close(client_fd);
            return;
        }

        struct epoll_event client_ev = {
            .events = EPOLLIN,
            .data.fd = client_fd
        };

        if (epoll_ctl(epoll_fd, EPOLL_CTL_ADD, client_fd, &client_ev) == -1) {
            fprintf(stderr, "Failed to epoll_ctl: on client_fd");
            close(client_fd);
            return;
        }

        users[next_user_slot].fd = client_fd;
        users[next_user_slot++].host_name = get_address(&client_addr);

        if (YAIRCS_USER_CONNECTED_ENABLED()) {
            YAIRCS_USER_CONNECTED(next_user_slot);
        }
        return;
    } else if (evt.events & (EPOLLHUP | EPOLLERR)) {
        close(target_fd);
    } else if (evt.events & EPOLLIN) {
        ssize_t bytes_read = read(target_fd, message_buffer, sizeof(message_buffer));

        if (bytes_read > 0) {
            // NULL terminate reused buffer
            if (bytes_read < sizeof(message_buffer)) {
                message_buffer[bytes_read] = '\0';
            }

            tcp_buf_t tcp_buffer;
            tcp_buffer.body = message_buffer;
            tcp_buffer.len = bytes_read;

            // TODO figure this out its not working
            int client_index = get_client_index(target_fd);

            if (client_index == -1) {
                fprintf(stderr, "Failed to find user for %d\n", target_fd);
                close(target_fd);
                return;
            }

            if (process_user_data(&users[client_index], tcp_buffer) != 0) {
                close(target_fd);
                // TODO fix

                if (YAIRCS_USER_DISCONNECTED_ENABLED()) {
                    YAIRCS_USER_DISCONNECTED(next_user_slot);
                }
            }
            return;
        }

        if (bytes_read == 0) {
            printf("Unable to read data killing connection\n");
            close(target_fd);
            return;
        }

        printf("Failed to read data\n");
    }
}

int connect_server() {
    struct sockaddr_in server_addr;
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd == -1) {
        fprintf(stderr, "Failed to get socket for TCP server\n");
        return -1;
    }

    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(6667);

    int bind_res = bind(server_fd, (struct sockaddr*)&server_addr, sizeof(server_addr));
    if (bind_res < 0) {
        fprintf(stderr, "Failed to bind server on socket %d. Closing server socket!\n", bind_res);
        close(server_fd);
        return -1;
    }

    int listen_res = listen(server_fd, SOMAXCONN);
    if (listen_res < 0) {
        fprintf(stderr, "Failed to listen on TCP server %d. Closing server socket!\n", listen_res);
        close(server_fd);
        return -1;
    }

    int nonblocking_res = set_nonblocking(server_fd);
    if (nonblocking_res == -1) {
        fprintf(stderr, "Failed to set nonblocking mode. Closing server socket!\n");
        return -1;
    }

    return server_fd;
}

int main() {
    int server_fd = connect_server();

    if (server_fd == -1) {
        fprintf(stderr, "Failed to create server\n");
        return -1;
    }

    int epoll_fd = epoll_create1(0);
    if (epoll_fd == -1) {
        fprintf(stderr, "Failed to create epoll");
        close(server_fd);
        return -1;
    }

    struct epoll_event ev = {
        .events = EPOLLIN,
        .data.fd = server_fd
    };

    if (epoll_ctl(epoll_fd, EPOLL_CTL_ADD, server_fd, &ev) == -1) {
        fprintf(stderr, "epoll_ctl: Failed");
        close(server_fd);
        close(epoll_fd);
        return -1;
    }

    struct epoll_event events[32];

    while(1) {
        int evts = epoll_wait(epoll_fd, events, 32, -1);
        if (evts == -1) {
            if (errno == EINTR) {
                continue;
            }

            fprintf(stderr, "epoll_wait: encountered error");
            break;
        }

        for (int i = 0; i < evts; i++) {
            process_event(events[i], server_fd, epoll_fd);
        }
    }

    close(server_fd);
    return 0;
}