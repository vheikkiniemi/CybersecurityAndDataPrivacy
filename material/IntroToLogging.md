> [!NOTE]
> **🇬🇧 Note on the use of AI:** AI tools such as ChatGPT, Gemini, and Copilot were used to help develop this material.  
> **🇫🇮 Huomio tekoälyn käytöstä:** Tämän materiaalin laatimisessa on hyödynnetty tekoälytyökaluja, kuten ChatGPT:tä, Geminiä ja Copilotia.  

# 📜 Logging from a Cybersecurity Perspective

## 🔎 1. What Is Logging?

**Logging is the process of recording events that occur in a system or application.** An event might be a successful login, a failed authentication attempt, a service starting, or an administrator changing a user account.

A log entry can help answer several questions:

| Question | Example |
|---|---|
| **When** did it happen? | A timestamp with a time zone |
| **Where** did it happen? | A hostname, service, or application |
| **Who** was involved? | A username, user ID, or source IP address |
| **What** happened? | An SSH authentication attempt |
| **What was the result?** | Authentication failed |

Not every log entry contains all this information. The available details depend on the service and its configuration.

> 💡 A log records what a system observed and was configured to record. It does not automatically provide a complete explanation of what happened.

## 🛡️ 2. Why Do Logs Matter for Security?

Logs help administrators detect suspicious activity, investigate incidents, and verify that security controls work.

| Purpose | Security question |
|---|---|
| **Detection** | Is someone repeatedly trying to guess passwords? |
| **Investigation** | What happened before and after a suspicious login? |
| **Accountability** | Which account performed an administrative action? |
| **Verification** | Did a firewall block the connection? |
| **Recovery** | When did the service start failing, and what changed beforehand? |

For example, a single failed login may result from a typing mistake. Repeated failures against several accounts, followed by a successful login, may deserve closer investigation.

**Context matters:** an unusual event is a reason to investigate, rather than proof of an attack.

## 🗂️ 3. Different Logs Answer Different Questions

A Linux system can produce several types of logs.

| Log type | What it may record | Security relevance |
|---|---|---|
| **Authentication logs** | Successful and failed logins, SSH activity, `sudo` authentication | Detecting suspicious access attempts |
| **System and service logs** | Service starts, failures, and configuration problems | Investigating disruption or unexpected changes |
| **Kernel logs** | Hardware events and certain security-related messages | Investigating system failures or blocked operations |
| **Firewall logs** | Connections or packets matching logging rules | Understanding permitted or blocked network activity |
| **Application logs** | Application errors and user actions selected by the developer | Investigating misuse and application incidents |
| **Audit logs** | Events selected by configured auditing rules | Tracking specific security-relevant operations |

**These logs do not appear automatically in the same place.** Some require additional software or explicit configuration.

For example, Linux does not necessarily record every file a user reads, edits, or deletes. Detailed monitoring of those operations requires suitable auditing rules.

## 🐧 4. Where Are Logs Stored in Linux?

Linux systems can store logs in the **systemd journal**, in **text files**, or in both. The available method depends on the system and its logging configuration.

| Method | How to read it | Typical environment |
|---|---|---|
| **Systemd journal** | `journalctl` | A host or virtual machine running systemd-journald |
| **Text log files** | `less`, `tail`, and `grep` | Hosts, virtual machines, and containers configured to write text logs |

**In our container environment, use the configured text log files.** A container may run without systemd-journald, so `journalctl` may be unavailable or contain no relevant entries.

Common examples include:

| Location or tool | Typical purpose |
|---|---|
| `journalctl` | Read the systemd journal |
| `/var/log/auth.log` | Authentication-related text logs on some Debian-based systems |
| `/var/log/syslog` | General system messages when configured |
| `/var/log/pipeline/` | Custom log directory used in our environment; inspect its contents to find the actual filenames |
| `/var/log/audit/audit.log` | Audit events when Linux auditing is installed and configured |
| Application-specific directories | Logs written by individual applications |

A directory name does not tell you which events its files contain. Check the actual filenames and entries. The examples below use `/var/log/auth.log`; **replace that path with the log file configured in your container**.

### 📁 Find the Available Text Logs

List the log directory and the custom pipeline directory:

```bash
ls -lh /var/log
```

```bash
ls -lh /var/log/pipeline
```

The second command applies when that directory exists. A missing `auth.log` does not mean logging is disabled: events may be in a custom file, the journal, or another configured destination.

### 💻 Read Logs Using Either Method

Run these commands on the machine or inside the container whose logs you want to inspect.

| Purpose | Systemd journal | Text log file |
|---|---|---|
| Browse entries | `journalctl` | `less /var/log/auth.log` |
| Show the latest 30 entries | `journalctl -n 30` | `tail -n 30 /var/log/auth.log` |
| Follow new entries | `journalctl -f` | `tail -F /var/log/auth.log` |
| Find SSH messages | `journalctl -t sshd` | `grep -F 'sshd[' /var/log/auth.log` |
| Find failed password attempts | `journalctl --grep='Failed password'` | `grep -F 'Failed password' /var/log/auth.log` |
| Find entries containing a username | `journalctl --grep='student17'` | `grep -F 'student17' /var/log/auth.log` |

Text searches match message content. A username match can appear in different roles, such as the target account or part of a command; read the complete entry before interpreting it.

Press **Ctrl+C** to stop following. In a pager such as `less`, press **q** to quit. In `less`, use `/Failed password` to search and **n** to move to the next match.

`tail -F` follows the filename and retries if the file is replaced, which is useful during log rotation.

### ⏱️ Filter by Boot or Time

The journal supports structured filters:

```bash
journalctl -b
```

```bash
journalctl --since "1 hour ago"
```

Plain text tools do not automatically understand boot boundaries or relative times. To find a particular minute in a file using traditional syslog timestamps, match the timestamp as written:

```bash
grep -F 'Dec  7 07:09:' /var/log/auth.log
```

Traditional syslog timestamps may use two spaces before a single-digit day. If your file uses an ISO timestamp instead, match that format, for example:

```bash
grep -F '2026-12-07T07:09:' /var/log/auth.log
```

These examples select one minute, not the last hour. Always inspect the timestamp format first.

### 🔎 Read Nearby Events

Show matching lines with three surrounding lines on each side:

```bash
grep -n -C 3 -F 'Failed password' /var/log/auth.log
```

Nearby entries can reveal repeated attempts or a later successful login. On a shared system, adjacent lines may belong to different sessions. Compare timestamps, hostnames, process IDs, usernames, and source addresses.

### 🗄️ Check Rotated Logs

Older entries may have moved into rotated files. Where these filenames exist, inspect the previous file and compressed archives:

```bash
less /var/log/auth.log.1
```

```bash
zgrep -F 'Failed password' /var/log/auth.log.*.gz
```

Rotation names and retention periods depend on configuration. Journal retention also varies: some systems preserve entries across reboots, while others keep them only temporarily.

> 🔐 Your account determines which logs you can read. Use `sudo` only if you are authorized and have the required privileges, for example `sudo tail -n 30 /var/log/auth.log`. Missing output can result from permissions, filters, retention, logging configuration, or the absence of matching events. Journal and text-file output need not contain the same events.

## 🧩 5. How to Read a Log Entry

The following is a simplified, fictional SSH log entry:

```text
Dec 06 10:15:42 lab-server sshd[2451]: Failed password for student17 from 192.0.2.45 port 51324 ssh2
```

| Part | Meaning |
|---|---|
| `Dec 06 10:15:42` | Time recorded for the event |
| `lab-server` | Host that produced the entry |
| `sshd` | Service that produced the message |
| `[2451]` | Process ID |
| `Failed password` | Authentication result |
| `student17` | Account used in the attempt |
| `192.0.2.45` | Source IP address observed by the server |
| `51324` | Client-side network port |

This entry indicates that a password authentication attempt failed.

It does **not** establish:

- Who physically made the attempt.
- Whether the attempt was malicious.
- Whether the same person later authenticated successfully.
- Whether the source IP uniquely identifies one device or person.

For example, several students may share the same public IP address through the campus network.

## 👤 6. Accounts and Identity on a Shared Linux System

In our environment, each student has a separate account with an anonymous username.

This allows events to be associated with individual accounts without placing students’ names directly in the usernames. However, **an anonymous-looking username does not guarantee anonymity**.

If a teacher can connect a username to a student, the account is pseudonymous in that context. Logs may also contain IP addresses, timestamps, and other identifying details.

### Account Attribution Has Limits

An event recorded under `student17` shows that the system associated the event with that account. It does not, by itself, prove which person used the account.

Reliable attribution depends on practices such as:

- Keeping credentials private.
- Using personal accounts consistently.
- Protecting SSH private keys.
- Logging out of shared workstations.
- Maintaining accurate timestamps.

You can inspect your current identity with:

```bash
whoami
```

```bash
id
```

The username is a readable label. The **user ID (UID)** is the numeric identifier Linux uses for many ownership and permission decisions.

> 💡 Account names and numeric IDs can change or be reused. Investigations must consider the account information that applied when the event occurred.

## 🚩 7. Recognizing Suspicious Patterns

Security analysis usually involves a sequence of events, rather than one isolated line.

| Observed pattern | Possible explanation | Useful next check |
|---|---|---|
| Several failed logins to one account | Typing mistakes or password guessing | Timing, source addresses, and later successful logins |
| Failed logins to many accounts | Automated scanning or attempts against multiple accounts | Targeted usernames and repetition |
| Successful login at an unusual time | Legitimate remote work or compromised credentials | Expected activity and events after the login |
| Repeated denied administrative attempts | Misunderstanding permissions or attempted privilege misuse | Account permissions and the requested action |
| Unexpected service restart | Maintenance, a crash, or deliberate disruption | Service messages immediately before the restart |
| A gap in expected logs | Quiet activity, collection failure, retention, or tampering | Logging service status and other evidence |

A useful investigation method is:

1. Identify the event that raised concern.
2. Examine nearby events.
3. Compare information from other relevant logs.
4. Consider ordinary explanations.
5. State what the evidence supports and what remains uncertain.

## ⏱️ 8. Timestamps and Event Order

Timestamps help reconstruct a sequence:

| Time | Fictional event |
|---|---|
| 10:15:42 | Failed login to `student17` |
| 10:15:48 | Another failed login to `student17` |
| 10:16:03 | Successful login to `student17` |
| 10:17:12 | Administrative command requested through `sudo` |

This sequence could reflect a student correcting a mistyped password and then performing an authorized task. It could also justify further investigation if the activity was unexpected.

When comparing logs, check:

- **Time zone:** Are all timestamps expressed in the same zone?
- **Clock accuracy:** Are system clocks synchronized?
- **Precision:** Are seconds or fractions of seconds recorded?
- **Timestamp meaning:** Does the time represent the event or its later collection?

Check the system’s current time and time zone with:

```bash
date
```

Containers commonly share the host’s kernel clock, but their displayed time zone can differ. Compare the time zone with the timestamps in the logs.

On a system using systemd, inspect time settings with:

```bash
timedatectl
```

## 📝 9. Shell History Is Not a Security Audit Log

Your shell may maintain a history of commands:

```bash
history
```

This can help you remember your own work, but it is not a dependable record of everything done on the system.

Shell history can be incomplete, changed, disabled, or deleted. Commands from an active session may not yet be saved to a history file. Actions performed through applications or other execution methods may not appear there.

Similarly, a `sudo` log entry may record a command started through `sudo`, but it does not necessarily record every action performed inside an elevated shell.

> 💡 **Command history helps the user. Security logging provides evidence according to the logging configuration.**

## 🧪 10. Creating a Harmless Test Event

The `logger` command can send a message through the system logging facility:

```bash
logger -t logging-demo "Practice event from $(whoami)"
```

### Systemd Journal

On many systemd systems, search for the message with:

```bash
journalctl -t logging-demo --since "5 minutes ago"
```

### Text Log Files

If general syslog messages are routed to `/var/log/syslog`, search there:

```bash
grep -F 'logging-demo' /var/log/syslog
```

You can also start following the file in one terminal and run `logger` in another:

```bash
tail -F /var/log/syslog
```

**Use the configured destination in your container.** The default `logger` message is not necessarily routed to an authentication log or a custom pipeline log. If the file contains only authentication messages, the test event may not appear there.

If your logging configuration routes authentication-facility messages to the file you are studying, you can explicitly select that facility for a fictional test event:

```bash
logger -p authpriv.notice -t logging-demo "Practice event from $(whoami)"
```

Then search the configured authentication log, for example:

```bash
grep -F 'logging-demo' /var/log/auth.log
```

Whether either test is recorded depends on the logging service, its input sockets, routing configuration, and your permissions. `logger` does not write directly to the file named in the search command.

There is an important security lesson here: **the message text, tag, and requested facility are supplied by the user**. A message that says “administrator login successful” does not prove that an administrator logged in.

When interpreting a log, distinguish between trusted metadata added by the logging system and content supplied by a user or application.

## 🔐 11. Protecting Logs

Logs are useful only if they are available and sufficiently trustworthy.

| Protection | Why it matters |
|---|---|
| **Access control** | Limits who can read sensitive entries or modify log storage |
| **Remote collection** | Preserves a separate copy if the source system is compromised |
| **Time synchronization** | Supports comparison between systems |
| **Retention and rotation** | Keeps relevant history while managing storage |
| **Monitoring collection failures** | Helps detect when expected logs stop arriving |
| **Integrity controls** | Help identify unauthorized changes |

An attacker with sufficient privileges may alter local logs or disable logging. A separate log collector can make this harder, although it also needs protection.

Logs can also consume substantial storage. Retention and rotation must balance investigation needs, privacy, and available capacity.

## 🕵️ 12. Logging and Privacy

Security logs may contain personal or confidential information:

- Usernames and user IDs.
- IP addresses.
- Login times and activity patterns.
- File paths and command arguments.
- Application requests and error details.

**Log what is necessary for a defined purpose.** Avoid putting passwords, access tokens, private keys, or unnecessary personal content into log messages.

For example:

```text
Bad:  Login failed for student17 with password Summer2026!
Good: Login failed for student17: invalid credentials
```

Restrict access to logs and retain them for an appropriate period.

In our shared environment:

- Use only your own account and authorized commands.
- Use fictional data in test messages.
- Do not deliberately generate failed logins against other accounts.
- Avoid including other students’ log entries in screenshots or reports.
- Do not delete or modify shared system logs.