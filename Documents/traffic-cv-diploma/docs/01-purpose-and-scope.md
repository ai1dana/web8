# 1. Purpose and alignment with the requirements report

This document turns the initial requirements (FR-1 to FR-7, NFR-1 to NFR-5) into a design that can be built and measured. It covers the choice of computer-vision methods, data handling, system architecture, the dashboard prototype, the signal recommendation rule with its safety bounds, and the evaluation plan.

The scope is the one fixed in the requirements report: **one signalized intersection, recorded or test video, and a recommended signal phase duration**. The prototype does not control a real signal. Real controller integration, live camera streams, network-wide coordination ("green wave") and deployment certification are out of scope and appear only as future work. Every design decision is traced to a requirement in Section 7.

Two principles from the requirements report shape the design:

1. **Detection and traffic performance are evaluated separately.** A good detector does not by itself show that a signal plan is good (Reza et al., 2021; Yang et al., 2023).
2. **No general effectiveness claim is made in advance.** Results are reported against a fixed-time baseline, for defined scenarios, with the limits of the test data stated (Gorodokin et al., 2021; Shirazi et al., 2023).
