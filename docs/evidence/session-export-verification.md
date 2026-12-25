# What an export must keep, and what it must never show

Written December 25 at 9 AM, **after** the first version of this change. That version's requirements were
only its failing tests, committed one commit before the code (`c50054f`). This file does not replace a
specification written beforehand. It specifies the fixes that follow it.

A review of the rebuilt redaction found three gaps. Each gets a test that fails first
(`session-export-review-failing.txt`).

1. **A URL password on a diff line is redacted**, including when the address contains `-<digits>-`. Removing a
   line prefix must never hide what is found with one prefix fewer.
2. **A token after U+FFFE is redacted.** Removing a character must not join a token to the word before it.
3. **Text inside a result can't pull in another session's file.** A path that appears only in the text counts
   only inside this session's own `tool-results` folder.

**Passes when** those tests fail on `d14e6b9`, pass after the change, and the rest still pass.
