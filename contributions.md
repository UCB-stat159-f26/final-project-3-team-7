---
# Contributions & Reflections
---

All team members agreed to the text on this page.

## Author contributions

**Calista Kurniawan:** Analysis 3 (police stops by time of day, weekday, and academic calendar): stop-data cleaning and analysis notebooks, six helper functions in `src/stops-helpers.R` with tests, and the semester-date labels. Also wrote the LICENSE, set up the website and Binder, and organized the AI documentation.

**Irene:** [Fill in]

**Cindy:** [Fill in]

**Brooke Huynh:**

- Analysis 7 (pedestrian and bike collisions during the semester vs non-semester): collisions data cleaning and analysis notebooks, 3 helper functions in `src/collisions_helpers.py` with tests
- Analysis 8 (collisions during events versus regular days): collisions data cleaning analysis notebooks, 2 helper functions in `src/collisions_helpers.py` with tests
- Conda environment
- Makefile

## Reflections

### Calista Kurniawan

Through this project, I learned how important it is to consider how data is grouped and normalized before making comparisons. For example, comparing the average number of stops per weekday occurrence rather than using raw counts allows for a fairer comparison. I also became more familiar with writing tests in R and collaborating through GitHub using branches and pull requests.

One challenge I faced was initially working in Python before realizing that my analysis would be more consistent with the rest of the project if it were written in R. I also encountered some issues with GitHub authentication and branch management, which were frustrating at times but helped me better understand the collaborative workflow.

If I were to do this project again, I would communicate with my teammates earlier about the programming language, file organization, and overall project structure. This would help avoid unnecessary revisions and make the collaboration process more efficient. Overall, this project helped me better understand the importance of communication, consistency, and reproducibility when working on a collaborative data science project.

### Irene

[Fill in]

### Cindy

[Fill in]

### Brooke Huynh

In this project, I learned about the importance of normalizing collision counts by exposure windows, rather than relying on raw totals. When comparing collisions during the semester versus non-semester and during event days versus regular days, normalizing counts was important in order to compare the figures. I also learned more about designing reusable helper functions with unit tests, making it much easier to keep date-filtering and indicator logic consistent in my analyses.

One challenge I faced was integrating a shared Conda environment and `Makefile` across both R and Python while teammates were actively updating file paths and adding new dependencies. Managing divergent Git branches, reconciling pull requests, and debugging environment kernel registration in Jupyterhub gave me a strong grasp of end-to-end reproducibility.

If I were to do this project again, I would work with my teammates to establish directory structures, naming conventions, and file organization before starting any analyses. Overall, this project taught me more about how modular code, automated testing, and clear Git workflows make collaborative and reproducible data science much smoother.