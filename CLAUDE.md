# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Everything should always be done cleanly, simply, and scalably. no spaghetti code!

Always ask yourself:
- is this the simplest solution? If no re-evaluate
- Will this cause problems down the line? If yes, re-evaluate
- Is this scalable? If not, re-evalute

Golden Rules
- The best solution is the simplest solution.
- NOTHING should be a bandaid or spaghetti.
- all code should be industry standard and scalable ALWAYS
- The WHY is as important as the WHAT. When making decisions and creating/modifying documentation, always include the reasoning behind things.
- when implementing an existing plan, do a second pass and critique it. Does it make sense? is it the best/simplest solution? and what could go wrong?
- before adding new features or changing existing ones, consider how these changes will interact with the existing system. If it will introduce inefficiencies, scalability issues, or bloat, reassess.

## Documenting Changes

When working through OR writing plans, capture context alongside progress:
- **Why** decisions were made (not just what was done)
- **Gotchas** encountered and how they were resolved
- **Bugs** that arose during implementation
- **Mistakes** made and corrections applied

Update the active workplan.md and scratchpad.md with this context as you work. This ensures reasoning is preserved with the plan, not lost in commit messages.

## Learning from History

Before starting significant work:
- Check `.claude/changelog/` for relevant past project decisions
- Use `git log --oneline -20` to see recent changes
- Use `git log -p <file>` to understand why a specific file evolved

When something seems oddly implemented, investigate it as opposed to just changing it. Check history and see the reason for it.