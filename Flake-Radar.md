# Flake-Radar 



*The Core Problem: The "Flaky Test" Nightmare*



*In modern software companies, developers don’t just write code and push it straight to production. They use a system called Continuous Integration (CI) (using tools like GitHub Actions, Jenkins, or CircleCI).*



*Every time a developer submits new code, the CI system automatically spins up a virtual server, builds the application, and runs thousands of automated tests to make sure nothing is broken.*



*The Conflict: Hard Failures vs. Flaky Failures*

*A Genuine Bug (Hard Failure): The developer wrote bad code. The test fails code-wise. It will fail 100% of the time until the code is fixed. This is helpful.*



*A Flaky Test (Ghost Failure): The developer's code is perfectly fine. However, the test fails because a random cloud server blinked, a database took 2 milliseconds too long to respond, or two tests tried to access the same resource at the same time. If you run the test again without changing a single line of code, it passes.*





