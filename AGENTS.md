# Working on MotionShelf

Read [skills.md](skills.md) before changing this project. It explains how to run a separate development instance, find the code behind a feature, and test changes on Windows and macOS.

- Keep the interface and documentation in English. Preserve Indonesian and English search terms.
- Use a temporary library for testing. The user's sessions, imported files, and cached media stay local.
- Preserve the original scene numbers when filtering clips. Library search uses those numbers to look up timestamps and embeddings.
- Check [Desktop checks](.github/workflows/desktop.yml) and run the relevant tests before reporting results. Distinguish automated checks from live platform or browser tests.
- Review the staged diff before publishing. Keep changes scoped to the user's request and preserve existing work.
