---
# Contributions & Reflections
---

All team members agreed to the text on this page.

## Author contributions

**Calista Kurniawan:** Analysis 3 (police stops by time of day, weekday, and academic calendar): stop-data cleaning and analysis notebooks, six helper functions in `src/stops-helpers.R` with tests, and the semester-date labels. Also wrote the LICENSE, set up the website and Binder, and organized the AI documentation.

**Irene Chen:** 
- All parts of Analyses 1 and 2.  
- All functions in `src/helpers.R` as well as their corresponding tests.  
- Raw data files `raw-calls-for-service.csv` and `raw-cases.csv`.  
- All parts of the main report.  

**Cindy Wang:** 
- Analysis 4 (calls for service around campus vs rest of the city at different times of the year): calls for service cleaning and anaylysis notebooks 4 helper functions in `src/service_func.py`
- Test file for analysis 4 helper functions in `tests/testthat/test_calls_area_helpers.py`
- README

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

### Irene Chen

The most important lesson I learned from this project was repo organization and group coordination when working with many users on a project. Our group utilized branches throughout the project when working on specific parts, like individual analyses, the Makefile, and the main report. Using these branches helped us stay organized and prevented major merge conflicts. Furthermore, I learned about how to coordinate our work to prevent group members from running into work/timing conflicts. For example, before any of us started making changes to the repo, we laid out our analysis questions on a separate shared file to ensure none of us were working on the same question. We then set a target time for when individual analyses should be complete to allow enough time to work on the group portions of the project that required the entire repo with analyses complete. Overall, I was able to gain a lot of experience on working with many users on a project. 

With regard to my individual analyses, I was able to practice thorough investigation of research questions. Initially, I had wrote scripts for just one or two graphics per analysis, but quickly realized that the provided data sets contained other variables that could answer my analysis questions with far more detail and context. For example, representing variation in calls between hours of the day and days of week as a heatmap allowed me to see that afternoon calls were concentrated on weekdays and early morning calls were primarily made on weekends, rather than just claiming calls occurred in the afternoon across all days. 

One possible improvement for this project would be a clearer game plan with skeleton repo structures and deadlines established early on. This would prevent us from having to edit directory or file structures later on due to miscommunications, or having to wait a while for other members to complete certain parts of the project before working on another part. 

### Cindy Wang

Through this project, I learned about how importance it is to consider all types of situations when merging data to avoid mistakes or overlaps. When I merged the new calls for service data with the old one, I found that some of the calls had invalid time. Therefore, I decided that the logic of if the new one has a time, it would be replaced. Furthermore, I caught that they used different time zones, so I had to normalize it to the Pacific Time Zone. I also learned how useful it is to have our own branches and merge it into main when it is done. I think it is rlly helpful to have pull request so we can check and approve each other's codes. 

One challenge I faced was trying to understand and review my teammates code in R when I did mine in python since we had similar data. I was debating if I should use her cleaned data to do my analysis. To address my concerns, I reached out to the teammate through text and asked her to clarify how her data was cleaned and which files she used. It helped me to understand her code better and to produce analysis that didn't overlap hers. 

One thing I could have done better is to have an outline of what each person is doing earlier into the project. I would also have a requirement page we can check off and the general structure of the repo we are going for. This would prevent us from misunderstandings of file names and structures, and would make our process more efficient. 

### Brooke Huynh

In this project, I learned about the importance of normalizing collision counts by exposure windows, rather than relying on raw totals. When comparing collisions during the semester versus non-semester and during event days versus regular days, normalizing counts was important in order to compare the figures. I also learned more about designing reusable helper functions with unit tests, making it much easier to keep date-filtering and indicator logic consistent in my analyses.

One challenge I faced was integrating a shared Conda environment and `Makefile` across both R and Python while teammates were actively updating file paths and adding new dependencies. Managing divergent Git branches, reconciling pull requests, and debugging environment kernel registration in Jupyterhub gave me a strong grasp of end-to-end reproducibility.

If I were to do this project again, I would work with my teammates to establish directory structures, naming conventions, and file organization before starting any analyses. Overall, this project taught me more about how modular code, automated testing, and clear Git workflows make collaborative and reproducible data science much smoother.