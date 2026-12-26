#include "irc.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>
#include <arpa/inet.h>
#include <netinet/in.h>
#include <time.h>
#include "platform.h"
#ifdef MAC_OS_BUILD
#include "probes.h"
#else
#include "nix_probes.h"
#endif
#include "assert.h"


#define RLP_WELCOME 1
#define RPL_LISTSTART 321
#define RPL_LIST 322
#define RPL_LISTEND 323
#define RPL_NOTOPIC 331
#define RPL_TOPIC 332
#define RPL_TOPICWHOTIME 333
#define RPL_INVITING 341
#define RPL_NAMEREPLY 353
#define RPL_ENDOFNAMES 366
#define ERR_NOSUCHCHANNEL 403
#define ERR_NONICKNAMEGIVEN 431
#define ERR_ERRONEUSNICKNAME 432
#define ERR_NICKNAMEINUSE 433
#define ERR_NICKCOLLISION 436
#define ERR_USERNOTINCHANNEL 441
#define ERR_NOTONCHANNEL 442
#define ERR_USERONCHANNEL 443
#define ERR_NEEDMOREPARAMS 461
#define ERR_ALREADYREGISTERED 462
#define ERR_BADCHANNELKEY 475

char* server_name = "local";
char message_buffer[4096];
user_t users[65535];
int next_user_slot = 0;
channel_t channels [8192];
int next_channel_index = 0;

void process_cap(user_t* user, char* cmd, char* args, char* arg_ptr) {
    // https://modern.ircdocs.horse/#join-message
    if (strcasecmp(cmd, "LS") == 0) {
    }
}

void process_ping(user_t* user, char* message) {
    if (message == NULL) {
        message = "";
    }
    char res_buffer[512];
    int message_length = snprintf(res_buffer, sizeof(res_buffer), ":%s PONG %s :%s\r\n", server_name, server_name, message);
    send_response_to_user(user, res_buffer, message_length);
}

int is_nick_valid(char* nick) {
    if (
        strncmp(nick, ":", 1) == 0 && 
        strncmp(nick, "#", 1) == 0 &&
        strncmp(nick, "&#", 2) == 0 &&
        strchr(nick, " " != NULL)) {
        return 0;
    }

    return 1;
}

int is_nick_in_use(char* nick) {
    size_t user_count = sizeof(users) / sizeof(users[0]);
    for (int i = 0; i < user_count; i++) {
        if (users[i].nick == NULL) {
            continue;
        }

        if (strcasecmp(users[i].nick, nick) == 0) {
            return 1;
        }
    }

    return 0;
}

void process_nick(user_t* user, char* nick) {
    // https://modern.ircdocs.horse/#join-message
    char res_buffer[512];

    if (nick == NULL) {
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s :No nickname given\r\n",
            server_name, ERR_NONICKNAMEGIVEN,
            user->nick ? user->nick : "*"
        );
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    if (is_nick_valid(nick) != 1) {
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s :Erroneus nickname\r\n",
            server_name, ERR_ERRONEUSNICKNAME,
            user->nick ? user->nick : "*"
        );
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    if (is_nick_in_use(nick)) {
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s :Nickname is already in use\r\n",
            server_name, ERR_ERRONEUSNICKNAME,
            user->nick ? user->nick : "*"
        );
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s NICK %s\r\n",
        user->nick ? user->nick : "*",
        nick
    );

    free(user->nick);
    user->nick = strdup(nick);
    send_response_to_user(user, res_buffer, message_length);
}

void process_user(user_t* user, char* user_name, char* mode_param, char* real_name) {
    if (real_name == NULL) {
        char res_buffer[512];
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s USER :Not enough parameters\r\n",
            server_name, ERR_NEEDMOREPARAMS,
            user->nick ? user->nick : "*"
        );
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    if (user->user_name != NULL) {
        char res_buffer[512];
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s :You may not reregister\r\n",
            server_name, ERR_ALREADYREGISTERED,
            user->nick ? user->nick : "*"
        );
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    user->user_name = strdup(user_name);
    user->real_name = strdup(real_name);
}

channel_t* find_channel(char* name) {
    for (int i = 0; i < next_channel_index; i++) {
        if (channels[i].name != NULL && strcasecmp(channels[i].name, name) == 0) {
            return &channels[i];
        }
    }

    return NULL;
}

int get_channel_index(channel_t* channel) {
    for (int i = 0; i < next_channel_index; i++) {
        if (&channels[i] == channel) {
            return i;
        }
    }

    return -1;
}

channel_t* get_or_create_channel(char* channel_name, char* channel_key) {
    channel_t* channel = find_channel(channel_name);

    if (channel != NULL) {
        return channel;
    }

    if (next_channel_index >= 8192) {
        return NULL;
    }

    channel_t* new_channel = &channels[next_channel_index++];
    new_channel->participant_size = 0;
    
    new_channel->name = strdup(channel_name);
    
    if (channel_key != NULL) {
        new_channel->key = strdup(channel_key);
    }

    if (YAIRCS_CHANNEL_CREATED_ENABLED()) {
        YAIRCS_CHANNEL_CREATED(next_channel_index);
    }

    return new_channel;
}

void free_channel(channel_t* channel) {
    free(channel->topic);
    free(channel->name);
    free(channel->key);
    free(channel->created_at);
    free(channel->created_by);
    
    channel_t* last_channel = &channels[--next_channel_index];
    *channel = *last_channel;
    *last_channel = (channel_t){0};
    
    if (YAIRCS_CHANNEL_REMOVED_ENABLED()) {
        YAIRCS_CHANNEL_REMOVED(next_channel_index);
    }
}

char* get_current_timestamp_utc() {
    time_t now = time(NULL);
    struct tm utc_time;
    char* buffer = malloc(21);

    // TODO handle failure case
    if (gmtime_r(&now, &utc_time) != NULL) {
        strftime(buffer, sizeof(buffer), "%Y-%m-%dT%H:%M:%SZ", &utc_time);
    }

    return buffer;
}

int get_client_index(int fd) {
    size_t user_count = sizeof(users) / sizeof(users[0]);
    for (int i = 0; i < user_count; i++) {
        if (users[i].fd == fd) {
            return i;
        }
    }

    return -1;
}

void disconnect_user(int client_index) {
    user_t* current_user = &users[client_index];
    user_t* last_user = &users[next_user_slot - 1];

    for (int i = 0; i < next_channel_index; i++) {
        channel_t* channel = &channels[i];
        int current_user_seen = 0;
        int last_user_seen = 0;
        for (int j = 0; j < channel->participant_size; j++) {
            if (channel->participants[j] == current_user) {
                channel->participants[j] = channel->participants[--channel->participant_size];
                channel->participants[channel->participant_size] = NULL;
                current_user_seen = 1;
            }

            if (channel->participants[j] == last_user) {
                channel->participants[j] = current_user;
                last_user_seen = 1;
            }

            if (current_user_seen == 1 && last_user_seen == 1) {
                break;
            }
        }
    }

    free(current_user->host_name);
    free(current_user->nick);
    free(current_user->real_name);
    free(current_user->user_name);

    *current_user = *last_user;
    *last_user = (user_t){0};
    next_user_slot--;

    if (YAIRCS_USER_DISCONNECTED_ENABLED()) {
        YAIRCS_USER_DISCONNECTED(next_user_slot);
    }
}

int add_channel_topic(user_t* user, channel_t* channel, char* buffer, int buffer_size) {
    if (channel->topic != NULL) {
        return snprintf(
            buffer, buffer_size,
            ":%s %03d %s %s :%s\r\n",
            server_name, RPL_TOPIC, 
            user->nick ? user->nick : "*",
            channel->name, channel->topic
        );
    }

    return snprintf(
        buffer, buffer_size,
        ":%s %03d %s %s :No topic is set\r\n",
        server_name, RPL_NOTOPIC,
        user->nick ? user->nick : "*",
        channel->name
    );
}

int add_names(user_t* user, channel_t* channel, char* buffer, int max_buffer_size, int used_size) {
    int message_length = used_size;
    int bytes_used = snprintf(
        buffer + message_length, max_buffer_size - message_length,
        ":%s %03d %s = %s :",
        server_name, RPL_NAMEREPLY, user->nick, channel->name 
    );

    if (bytes_used >= max_buffer_size - message_length) {
        send_response_to_user(user, buffer, message_length);
        message_length = 0;
        bytes_used = snprintf(
            buffer, max_buffer_size,
            ":%s %03d %s = %s :",
            server_name, RPL_NAMEREPLY, user->nick, channel->name 
        );

        if (bytes_used == -1 || bytes_used >= max_buffer_size - message_length) {
            fprintf(stderr, "Failed to write bytes on name listing");
            return 0;
        }
    }

    message_length += bytes_used;

    for (int i = 0; i < channel->participant_size; i++) {
        user_t* participant = channel->participants[i];
        if (participant == NULL || participant->connection_established != 1) {
            continue;
        }

        assert(participant->nick != NULL);

        bytes_used = snprintf(
            buffer + message_length, max_buffer_size - message_length - 2,
            " %s",
            participant->nick 
        );
        if (bytes_used >= max_buffer_size - message_length - 2) {
            bytes_used = snprintf(buffer + message_length, max_buffer_size - message_length, "\r\n");
            send_response_to_user(user, buffer, message_length + bytes_used);
            message_length = 0;
            bytes_used = snprintf(
                buffer, max_buffer_size,
                ":%s %03d %s = %s : %s",
                server_name, RPL_NAMEREPLY, user->nick, channel->name, participant->nick 
            );

            if (bytes_used == -1 || bytes_used >= max_buffer_size - message_length) {
                fprintf(stderr, "Failed to write bytes on name listing");
                return 0;
            }
        }

        message_length += bytes_used;
    }

    bytes_used = snprintf(
        buffer + message_length, max_buffer_size - message_length,
        "\r\n:%s %03d %s %s :End of /Names list\r\n",
        server_name, RPL_ENDOFNAMES, user->nick, channel->name
    );
    if (bytes_used >= max_buffer_size - message_length) {
        send_response_to_user(user, buffer, message_length);
        message_length = 0;
        bytes_used = snprintf(
            buffer, max_buffer_size,
            "\r\n:%s %03d %s %s :End of /Names list\r\n",
            server_name, RPL_ENDOFNAMES, user->nick, channel->name
        );
        if (bytes_used == -1 || bytes_used >= max_buffer_size - message_length) {
            fprintf(stderr, "Failed to write bytes on name listing");
            return 0;
        }
    }

    message_length += bytes_used;

    return message_length;
}

void process_join(user_t* user, char* channel_name, char* channel_key) {
    // https://modern.ircdocs.horse/#join-message
    // TODO validation

    char res_buffer[1024]; 
    channel_t* channel = get_or_create_channel(channel_name, channel_key);

    if (channel == NULL) {
        // Sorry bro overflow
        return;
    }

    if (channel->key != NULL && (channel_key == NULL || strcasecmp(channel->key, channel_key) != 0)) {
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s %s :Cannot join channel (+k)\r\n",
            server_name, ERR_BADCHANNELKEY,
            user->nick ? user->nick : "*",
            channel_name
        );
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    if (channel->participant_size >= 4095) {
        // This is past our bounds
        fprintf(stderr, "Too many participants in %s", channel->name);
        return;
    }

    int user_on_channel = 0;
    for (int i = 0; i < channel->participant_size; i++) {
        if (strcasecmp(channel->participants[i]->nick, user->nick) == 0) {
            user_on_channel = 1;
        }
    }

    if (user_on_channel == 0) {
        channel->participants[channel->participant_size++] = user;
    }

    // Joined channel
    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s JOIN %s\r\n",
        user->nick ? user->nick : "*",
        channel_name
    );

    // Topic
    message_length += add_channel_topic(user, channel, res_buffer + message_length, sizeof(res_buffer) - message_length);

    // Who created the channel
    if (channel->created_by != NULL) {
        message_length += snprintf(
            res_buffer + message_length, sizeof(res_buffer) - message_length,
            ":%s %03d %s %s %s\r\n",
            server_name, RPL_TOPICWHOTIME, channel_name,
            channel->created_by, channel->created_at
        );
    } else {
        channel->created_by = strdup(user->nick ? user->nick : "*");
        channel->created_at = get_current_timestamp_utc();
    }
    
    // List of users in the channel
    message_length = add_names(user, channel, res_buffer, sizeof(res_buffer), message_length);

    if (message_length > 0) {
        send_response_to_user(user, res_buffer, message_length);
    }
}

void send_no_such_channel(user_t* user, char* channel_name) {
    char res_buffer[512];
    int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s %s :No such channel\r\n",
            server_name, ERR_NOSUCHCHANNEL,
            user->nick ? user->nick : "*",
            channel_name
        );

    send_response_to_user(user, res_buffer, message_length);
}

// TODO once validation is done notice will have to change
void process_private_message(user_t* user, char* target, char* message) {
    // https://modern.ircdocs.horse/#privmsg-message
    // TODO validation
    // For now lets just assume we can only support channels
    channel_t* channel = find_channel(target);

    if (channel == NULL) {
        send_no_such_channel(user, target);
        return;
    }

    char res_buffer[1024];
    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s!%s@%s PRIVMSG %s %s\r\n",
        user->nick,
        user->user_name,
        user->host_name,
        target,
        message
    );
    for (int i = 0; i < channel->participant_size; i++) {
        user_t* participant = channel->participants[i];
        // Don't send to self
        if (participant == NULL || participant == user) {
            continue;
        }

        send_response_to_user(participant, res_buffer, message_length);
    }
}

void send_not_in_channel(user_t* user, char* channel_name) {
    char res_buffer[512];
    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s %03d %s %s :You're not on that channel\r\n",
        server_name, ERR_NOTONCHANNEL,
        user->nick ? user->nick : "*",
        channel_name
    );

    send_response_to_user(user, res_buffer, message_length);
}

void process_part(user_t* user, char* channel_name, char* reason) {
    // https://modern.ircdocs.horse/#part-message
    channel_t* channel = find_channel(channel_name);

    if (channel == NULL) {
        send_no_such_channel(user, channel_name);
        return;
    }

    int channel_index = -1;
    for (int i = 0; i < channel->participant_size; i++) {
        if (channel->participants[i] == user) {
            channel_index = i;
            break;
        }
    }

    if (channel_index == -1) {
        send_not_in_channel(user, channel_name);
        return;
    }

    channel->participants[channel_index] = channel->participants[--channel->participant_size];
    channel->participants[channel->participant_size] = NULL;

    if (channel->participant_size == 0) {
        free_channel(channel);
        return;
    }

    if (reason == NULL) {
        return;
    }

    char res_buffer[1024];
    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s!%s@%s PRIVMSG %s %s\r\n",
        user->nick,
        user->user_name,
        user->host_name,
        channel_name,
        reason
    );
    for (int i = 0; i < channel->participant_size; i++) {
        user_t* participant = channel->participants[i];
        // Don't send to self
        if (participant == NULL || participant == user) {
            continue;
        }

        send_response_to_user(participant, res_buffer, message_length);
    }
}

void process_topic(user_t* user, char* channel_name, char* topic) {
    // https://modern.ircdocs.horse/#topic-message
    char res_buffer[1024]; 
    channel_t* channel = find_channel(channel_name);

    if (channel == NULL) {
        send_no_such_channel(user, channel_name);
        return;
    }

    int channel_index = -1;
    for (int i = 0; i < channel->participant_size; i++) {
        if (channel->participants[i] == user) {
            channel_index = i;
            break;
        }
    }

    if (channel_index == -1) {
        send_not_in_channel(user, channel_name);
        return;
    }

    if (topic == NULL) {
        int message_length = add_channel_topic(user, channel, res_buffer, sizeof(res_buffer));
        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    if (channel->topic != NULL) {
        free(channel->topic);
    }
    channel->topic = strdup(topic);

    for (int i = 0; i < channel->participant_size; i++) {
        user_t* participant = channel->participants[i];
        if (participant == NULL) {
            continue;
        }
        
        int message_length = add_channel_topic(participant, channel, res_buffer, sizeof(res_buffer));
        send_response_to_user(participant, res_buffer, message_length);
    }
}

void process_quit(user_t* user, char* reason) {
    // https://modern.ircdocs.horse/#quit-message
    char res_buffer[1024];
    for (int i = 0; i < next_channel_index; i++) {
        channel_t* channel = &channels[i];
        int channel_index = -1;
        for (int i = 0; i < channel->participant_size; i++) {
            if (channel->participants[i] == user) {
                channel_index = i;
                break;
            }
        }

        if (channel_index == -1) {
            continue;
        }

        channel->participant_size--;
        channel->participants[channel_index] = channel->participants[channel->participant_size];

        if (channel->participant_size == 0) {
            free_channel(channel);
        }

        for (int i = 0; i < channel->participant_size; i++) {
            user_t* participant = channel->participants[i];
            if (participant == NULL) {
                continue;
            }
        
            int message_length = snprintf(
                res_buffer, sizeof(res_buffer),
                ":%s!%s@%s PRIVMSG %s %s\r\n",
                user->nick,
                user->user_name,
                user->host_name,
                channel->name,
                reason
            );

            send_response_to_user(participant, res_buffer, message_length);
        }
    }
}

void process_names(user_t* user, char* channel_name) {
    // https://modern.ircdocs.horse/#names-message
    channel_t* channel = find_channel(channel_name);

    // Doc does not say to not found odd, its probably a doc mistake.
    if (channel == NULL) {
        return;
    }

    char res_buffer[1024];
    int message_length = add_names(user, channel, res_buffer, sizeof(res_buffer), 0);

    if (message_length > 0) {
        send_response_to_user(user, res_buffer, message_length);
    }
}

void process_list(user_t* user) {
    // https://modern.ircdocs.horse/#list-message
    char res_buffer[1024];

    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s %03d %s Channel: Users Name\r\n",
        server_name, RPL_LISTSTART, user->nick
    );

    for (int i = 0; i < next_channel_index; i++) {
        channel_t channel = channels[i];

        if (channel.name == NULL) {
            continue;
        }

        int bytes_used = snprintf(
            res_buffer + message_length, sizeof(res_buffer) - message_length,
            ":%s %03d %s %s %d : %s\r\n",
            server_name, RPL_LIST, user->nick,
            channel.name, channel.participant_size, channel.topic
        );

        // We overflowed the buffer with channel data
        if (bytes_used >= sizeof(res_buffer) - message_length) {
            send_response_to_user(user, res_buffer, message_length);
            message_length = 0;
            bytes_used = snprintf(
                res_buffer, sizeof(res_buffer),
                ":%s %03d %s %s %d : %s\r\n",
                server_name, RPL_LIST, user->nick,
                channel.name, channel.participant_size, channel.topic
            );

            // Just not our day
            if (bytes_used == -1) {
                fprintf(stderr, "Failed to write bytes on channel listing");
                return;
            }
        }

        message_length += bytes_used;
    }

    int bytes_used = snprintf(
        res_buffer + message_length, sizeof(res_buffer) - message_length,
        ":%s %03d %s: End of /LIST\r\n",
        server_name, RPL_LISTEND, user->nick
    );

    if (bytes_used == -1) {
        send_response_to_user(user, res_buffer, message_length);
        message_length = 0;
        bytes_used = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s: End of /LIST\r\n",
            server_name, RPL_LISTEND, user->nick
        );

        // Just not our day
        if (bytes_used == -1) {
            fprintf(stderr, "Failed to write bytes on channel listing");
            return;
        }
    }

    message_length += bytes_used;
    send_response_to_user(user, res_buffer, message_length);
}

void process_invite(user_t* user, char* nick, char* channel_name) {
    // https://modern.ircdocs.horse/#invite-message
    channel_t* channel = find_channel(channel_name);

    if (channel == NULL) {
        send_no_such_channel(user, channel_name);
        return;
    }

    user_t* recipient;
    for (int i = 0; i < sizeof(users) / sizeof(users[0]); i++) {
        if (strcasecmp(users[i].nick, nick) == 0) {
            recipient = &users[i];
            break;
        }
    }

    if (recipient == NULL) {
        // recipient not found spec does not say what to do
        return;
    }

    int channel_index = -1;
    int user_on_channel = 0;
    for (int i = 0; i < channel->participant_size; i++) {
        if (channel->participants[i] == user) {
            channel_index = i;
        }

        if (strcasecmp(channel->participants[i]->nick, nick) == 0) {
            user_on_channel = 1;
        }
    }

    if (channel_index == -1) {
        send_not_in_channel(user, channel_name);
        return;
    }

    char res_buffer[512];

    if (user_on_channel == 1) {
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            "%s %03d %s %s %s: is already on channel\r\n",
            server_name, ERR_USERONCHANNEL, user->nick,
            nick, channel_name
        );

        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        "%s %03d %s %s %s\r\n",
        server_name, RPL_INVITING, user->nick,
        nick, channel_name
    );
    send_response_to_user(user, res_buffer, message_length);

    message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s!%s@%s INVITE %s %s\r\n",
        user->nick,
        user->user_name,
        user->host_name,
        nick,
        channel_name
    );
    send_response_to_user(recipient, res_buffer, message_length);
}

void process_kick(user_t* user, char* channel_name, char* nick, char* message) {
    // https://modern.ircdocs.horse/#kick-message
    channel_t* channel = find_channel(channel_name);

    if (channel == NULL) {
        send_no_such_channel(user, channel_name);
        return;
    }

    user_t* recipient;
    for (int i = 0; i < sizeof(users) / sizeof(users[0]); i++) {
        if (strcasecmp(users[i].nick, nick) == 0) {
            recipient = &users[i];
            break;
        }
    }

    if (recipient == NULL) {
        // recipient not found spec does not say what to do
        return;
    }

    int channel_index = -1;
    int user_on_channel = 0;
    for (int i = 0; i < channel->participant_size; i++) {
        if (channel->participants[i] == user) {
            channel_index = i;
        }

        if (strcasecmp(channel->participants[i]->nick, nick) == 0) {
            user_on_channel = 1;
            channel->participant_size--;
            channel->participants[i] = channel->participants[channel->participant_size];
        }
    }

    if (channel_index == -1) {
        send_not_in_channel(user, channel_name);
        return;
    }

    char res_buffer[512];

    if (user_on_channel == 0) {
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            "%s %03d %s %s %s: They aren't on that channel\r\n",
            server_name, ERR_USERNOTINCHANNEL, user->nick,
            nick, channel_name
        );

        send_response_to_user(user, res_buffer, message_length);
        return;
    }

    int message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        "%s %03d %s %s %s\r\n",
        server_name, RPL_INVITING, user->nick,
        nick, channel_name
    );
    send_response_to_user(user, res_buffer, message_length);

    message_length = snprintf(
        res_buffer, sizeof(res_buffer),
        ":%s!%s@%s KICK %s %s %s\r\n",
        user->nick,
        user->user_name,
        user->host_name,
        channel_name,
        nick,
        message
    );
    send_response_to_user(recipient, res_buffer, message_length);
}

int process_user_data(user_t* user, tcp_buf_t tcp_buffer) {
    if (YAIRCS_PROCESS_USER_DATA_ENTRY_ENABLED()) {
        YAIRCS_PROCESS_USER_DATA_ENTRY(user->fd, tcp_buffer.body);
    }

    int terminate_session = 0;
    char *save_ptr = NULL;
    char *cmd_line = strtok_r(tcp_buffer.body, "\r\n", &save_ptr);

    while (cmd_line != NULL) {
        char *cmd_save_ptr = NULL;
        char *user_cmd = strtok_r(cmd_line, " ", &cmd_save_ptr);

        if (user_cmd == NULL) {
            cmd_line = strtok_r(NULL, "\r\n", &save_ptr);
            continue;
        }

        if (strcasecmp(user_cmd, "CAP") == 0) {
            char* cap_command = strtok_r(NULL, " ", &cmd_save_ptr);
            process_cap(user, cap_command, user_cmd, cmd_save_ptr);
        } else if (strcasecmp(user_cmd, "NICK") == 0) {
            char* nick = strtok_r(NULL, " ", &cmd_save_ptr);
            process_nick(user, nick);
        } else if (strcasecmp(user_cmd, "USER") == 0) {
            char* user_param = strtok_r(NULL, " ", &cmd_save_ptr);
            char* mode_param = strtok_r(NULL, " ", &cmd_save_ptr);
            char* real_name = strtok_r(NULL, " ", &cmd_save_ptr);
            process_user(user, user_param, mode_param, real_name);
        } else if (strcasecmp(user_cmd, "PING") == 0) {
            char* message = strtok_r(NULL, " ", &cmd_save_ptr);
            process_ping(user, message);
        } else if (strcasecmp(user_cmd, "JOIN") == 0) {
            // TODO support multi channel joins
            char* channel = strtok_r(NULL, " ", &cmd_save_ptr);
            char* channel_key = strtok_r(NULL, " ", &cmd_save_ptr);
            process_join(user, channel, channel_key);
        } else if (strcasecmp(user_cmd, "PRIVMSG") == 0) {
            char* target = strtok_r(NULL, " ", &cmd_save_ptr);
            char* message = strtok_r(NULL, "", &cmd_save_ptr);
            process_private_message(user, target, message);
        } else if (strcasecmp(user_cmd, "NOTICE") == 0) {
            char* target = strtok_r(NULL, " ", &cmd_save_ptr);
            char* message = strtok_r(NULL, "", &cmd_save_ptr);
            process_private_message(user, target, message);
        } else if (strcasecmp(user_cmd, "PART") == 0) {
            char* target = strtok_r(NULL, " ", &cmd_save_ptr);
            char* message = strtok_r(NULL, "", &cmd_save_ptr);
            process_part(user, target, message);
        } else if (strcasecmp(user_cmd, "TOPIC") == 0) {
            char* channel = strtok_r(NULL, " ", &cmd_save_ptr);
            char* topic = strtok_r(NULL, "", &cmd_save_ptr);
            process_topic(user, channel, topic + 1);
        } else if (strcasecmp(user_cmd, "QUIT") == 0) {
            char* reason = strtok_r(NULL, "", &cmd_save_ptr);
            process_quit(user, reason);
            terminate_session = 1;
        } else if (strcasecmp(user_cmd, "NAMES") == 0) {
            char* channel_name = strtok_r(NULL, "", &cmd_save_ptr);
            process_names(user, channel_name);
        } else if (strcasecmp(user_cmd, "LIST") == 0) {
            // TODO handle query commands
            process_list(user);
        } else if (strcasecmp(user_cmd, "INVITE") == 0) {
            char* nick = strtok_r(NULL, " ", &cmd_save_ptr);
            char* channel_name = strtok_r(NULL, " ", &cmd_save_ptr);
            process_invite(user, nick, channel_name);
        } else if (strcasecmp(user_cmd, "KICK") == 0) {
            // TODO handle multiple user kick
            char* channel_name = strtok_r(NULL, " ", &cmd_save_ptr);
            char* nick = strtok_r(NULL, " ", &cmd_save_ptr);
            char* kick_message = strtok_r(NULL, "", &cmd_save_ptr);
            process_kick(user, channel_name, nick, kick_message);
        }

        cmd_line = strtok_r(NULL, "\r\n", &save_ptr);
    }

    if (user->connection_established != 1 && user->nick != NULL && user->user_name != NULL) {
        user->connection_established = 1;
        char res_buffer[512];
        int message_length = snprintf(
            res_buffer, sizeof(res_buffer),
            ":%s %03d %s :Welcome to IRC %s!%s@%s\r\n",
            server_name, RLP_WELCOME, user->nick,
            user->nick, user->user_name, user->host_name
        );
        send_response_to_user(user, res_buffer, message_length);
    }

    if (YAIRCS_PROCESS_USER_DATA_EXIT_ENABLED()) {
        YAIRCS_PROCESS_USER_DATA_EXIT();
    }
    return terminate_session;
}