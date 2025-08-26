        document.addEventListener("DOMContentLoaded", () => {
            const addSubsection = (sectionId, previewSectionId, type) => {
                const section = document.getElementById(sectionId);
                const previewSection = document.getElementById(previewSectionId);

                const subsection = document.createElement("div");
                subsection.className = "subsection";

                let subsectionHTML = "";

                if (type === "education") {
                    // Education-specific fields
                    subsectionHTML = `
                        <label>Institution Name:</label>
                        <input type="text" class="institution" placeholder="Enter Institution Name">
                        <label>Degree:</label>
                        <input type="text" class="degree" placeholder="Enter Degree (e.g., B.Tech)">
                        <label>Field of Study:</label>
                        <input type="text" class="field-of-study" placeholder="Enter Field of Study (e.g., Computer Science)">
                        <label>Start Date:</label>
                        <input type="month" class="start-date">
                        <label>End Date/Present:</label>
                        <input type="month" class="end-date">
                        <label>Description:</label>
                        <textarea placeholder="Enter details here..."></textarea>
                        <button type="button" class="add-point">Add Point</button>
                        <ul class="points"></ul>
                        
                    `;
                } else if (type === "experiences") {
                    // Experience-specific fields (Company & Role instead of Title)
                    subsectionHTML = `
                        <label>Role:</label>
                        <input type="text" class="role" placeholder="Enter Role (e.g., Technology Summer Intern)">
                        <label>Company:</label>
                        <input type="text" class="company" placeholder="Enter Company Name">
                        <label>Start Date:</label>
                        <input type="month" class="start-date">
                        <label>End Date/Present:</label>
                        <input type="month" class="end-date">
                        <label>Description:</label>
                        <textarea placeholder="Enter details here..."></textarea>
                        <button type="button" class="add-point">Add Point</button>
                        <ul class="points"></ul>
                    `;
                } else {
                    // Default for projects
                    subsectionHTML = `
                        <label>Title:</label>
                        <input type="text" placeholder="Project Title">
                        <label>Start Date:</label>
                        <input type="month" class="start-date">
                        <label>End Date/Present:</label>
                        <input type="month" class="end-date">
                        <label>Description:</label>
                        <textarea placeholder="Enter details here..."></textarea>
                        <button type="button" class="add-point">Add Point</button>
                        <ul class="points"></ul>

                    `;
                }

                subsection.innerHTML = subsectionHTML;
                section.appendChild(subsection);

                // Create a container for buttons to ensure correct alignment
                const buttonContainer = document.createElement("div");
                buttonContainer.style.display = "inline-flex";
                buttonContainer.style.gap = "5px"; // Ensures correct alignment
                buttonContainer.style.marginTop = "10px"; // Add some spacing

                // Add a Commit Changes button
                const commitButton = document.createElement("button");
                commitButton.textContent = "Commit Changes";
                commitButton.className = "commit-btn";
                commitButton.type = "button";
                commitButton.addEventListener("click", () => {
                    add_entry(type, subsection);
                });

                // Create the Remove button
                const removeButton = document.createElement("button");
                removeButton.textContent = "Remove";
                removeButton.className = "remove-btn";
                removeButton.type = "button";
                removeButton.addEventListener("click", () => {
                    const sectionName = type === "experiences" ? "experience" 
                                    : type === "projects" ? "project" 
                                    : "education";

                    const confirmDelete = confirm(`Are you sure you want to delete this ${sectionName}?`);
                    if (confirmDelete) {
                        section.removeChild(subsection);
                        previewSection.removeChild(previewSubsection);
                    }
                });

                // Append buttons in the correct order inside the container
                buttonContainer.appendChild(commitButton); // Commit Changes on the left
                buttonContainer.appendChild(removeButton); // Remove on the right

                // Append the button container to the subsection
                subsection.appendChild(buttonContainer);

                const previewSubsection = document.createElement("div");
                previewSubsection.className = "preview-subsection";

                if (type === "projects") {
                    previewSubsection.style.marginTop = "15px"; // Maintain correct spacing dynamically
                    previewSubsection.style.paddingBottom = "8px";
                }
                
                let previewHTML = "";
                if (type === "education") {
                    previewHTML = `
                        <div class="subsection-header">
                            <span >Start Month, Year - End Month, Year</span>
                            <div class="education-details">
                                <h4 class="degree-title">Degree (Field of Study), Institution Name</h4>
                                <ul class="description-list"></ul>
                            </div>
                        </div>
                    `;
                } 
                
                else if (type === "experiences") {
                    previewHTML = `
                        <div class="subsection-header">
                            <span>Start Month, Year - End Month, Year</span>
                            <div class="experience-details">
                                <h4 class="job-title">Role</h4>
                                <p class="company-name">Company</p>
                                <ul class="description-list"></ul>
                            </div>
                        </div>
                        
                    `;
                }
                
                else {
                    previewHTML = `
                        <div class="subsection-header">
                            <span>Start Month, Year - End Month, Year</span>
                            <div class="project-details">
                                <h4 class="project-title">Project Title</h4>
                                <ul class="description-list"></ul>
                            </div>
                        </div>
                    `;
                }

                previewSubsection.innerHTML = previewHTML;
                previewSection.appendChild(previewSubsection);


                if (type === "education") {
                    // Education-specific event listeners
                    const inputInstitution = subsection.querySelector(".institution");
                    const inputDegree = subsection.querySelector(".degree");
                    const inputFieldOfStudy = subsection.querySelector(".field-of-study");
                    const startDate = subsection.querySelector(".start-date");
                    const endDate = subsection.querySelector(".end-date");
                    const textarea = subsection.querySelector("textarea");
                    const pointsList = subsection.querySelector(".points");
                    const addPointButton = subsection.querySelector(".add-point");
                    const removeSubsectionButton = subsection.querySelector(".remove-subsection");

                    const previewHeader = previewSubsection.querySelector(".subsection-header span");
                    const previewDegree = previewSubsection.querySelector(".degree-title");
                    const previewPoints = previewSubsection.querySelector(".description-list");
                 
                    inputDegree.addEventListener("input", () => {
                        const degreeText = inputDegree.value || "Degree";
                        const fieldText = inputFieldOfStudy.value || "Degree";
                        const institution = inputInstitution.value || "Institution Name"; 
                        previewDegree.textContent = `${degreeText}(${fieldText}), ${institution}`;
                    });
                    
                    inputFieldOfStudy.addEventListener("input", () => {
                        const degreeText = inputDegree.value || "Degree";
                        const fieldText = inputFieldOfStudy.value || "Field of Study";
                        const institution = inputInstitution.value || "Institution Name";
                        previewDegree.textContent = `${degreeText}(${fieldText}), ${institution}`;
                    });

                    inputInstitution.addEventListener("input", () => {
                        const degreeText = inputDegree.value || "Degree";
                        const fieldText = inputFieldOfStudy.value || "Field of Study";
                        const institution = inputInstitution.value || "Institution Name";
                        previewDegree.textContent = `${degreeText}(${fieldText}), ${institution}`;
                    });
                    
                    const updateDates = () => {
                        const start = startDate.value ? startDate.value : "Start Month, Year";
                        const end = endDate.value ? endDate.value: "End Month, Year";
                        previewHeader.textContent = `${start} - ${end}`;
                    };

                    startDate.addEventListener("input", updateDates);
                    endDate.addEventListener("input", updateDates);
                    
                    // Add Points
                    addPointButton.addEventListener("click", () => {
                        if (textarea.value.trim() !== "") {
                            // Create list item for input
                            const newPointItem = document.createElement("li");
                            newPointItem.style.display = "flex";
                            newPointItem.style.alignItems = "center";
                            newPointItem.style.justifyContent = "space-between";
                            newPointItem.style.marginBottom = "5px";
                
                            // Create input field for the new point
                            const newPointInput = document.createElement("input");
                            newPointInput.type = "text";
                            newPointInput.className = "desc-point";
                            newPointInput.value = textarea.value;
                            newPointInput.style.flexGrow = "1";
                            newPointInput.style.marginRight = "8px";
                            newPointInput.oninput = () => updatePreview(type, id);
                
                            // Create ❌ remove button
                            const removeButton = document.createElement("button");
                            removeButton.textContent = "❌";
                            removeButton.className = "remove-point";
                            removeButton.style.background = "none";
                            removeButton.style.border = "none";
                            removeButton.style.cursor = "pointer";
                            removeButton.style.fontSize = "16px";
                            removeButton.style.color = "red";
                
                            // Remove point from both input and preview sections
                            removeButton.addEventListener("click", () => {
                                newPointItem.remove();
                                newPreviewPoint.remove();
                                updatePreview(type, id);
                            });
                
                            // Append elements
                            newPointItem.appendChild(newPointInput);
                            newPointItem.appendChild(removeButton);
                            pointsList.appendChild(newPointItem);
                
                            // Add corresponding preview point
                            const newPreviewPoint = document.createElement("li");
                            newPreviewPoint.textContent = textarea.value;
                            previewPoints.appendChild(newPreviewPoint);
                
                            // Clear textarea after adding the point
                            textarea.value = "";
                        }
                    });                   

                } else if (type === "experiences") {
                    // Experience-specific event listeners
                    const inputCompany = subsection.querySelector(".company");
                    const inputRole = subsection.querySelector(".role");
                    const startDate = subsection.querySelector(".start-date");
                    const endDate = subsection.querySelector(".end-date");
                    const textarea = subsection.querySelector("textarea");
                    const pointsList = subsection.querySelector(".points");
                    const addPointButton = subsection.querySelector(".add-point");
                    const removeSubsectionButton = subsection.querySelector(".remove-subsection");
                
                    const previewHeader = previewSubsection.querySelector(".subsection-header span");
                    const previewRole = previewSubsection.querySelector(".job-title");
                    const previewPoints = previewSubsection.querySelector(".description-list");
                    const previewCompany = previewSubsection.querySelector(".company-name");


                    // Function to update Role only
                    inputRole.addEventListener("input", () => {
                        previewRole.textContent = inputRole.value.trim() || "Role";
                    });
                
                    // Function to update Company only
                    inputCompany.addEventListener("input", () => {
                        previewCompany.innerHTML = inputCompany.value.trim() || "Company";
                    });
                
                    // Update Dates
                    const updateDates = () => {
                        const start = startDate.value ? startDate.value : "Start Month, Year";
                        const end = endDate.value ? endDate.value: "End Month, Year";
                        previewHeader.textContent = `${start} - ${end}`;
                    };
                
                    startDate.addEventListener("input", updateDates);
                    endDate.addEventListener("input", updateDates);
                
                    // Add Points
                    addPointButton.addEventListener("click", () => {
                        if (textarea.value.trim() !== "") {
                            // Create list item for input
                            const newPointItem = document.createElement("li");
                            newPointItem.style.display = "flex";
                            newPointItem.style.alignItems = "center";
                            newPointItem.style.justifyContent = "space-between";
                            newPointItem.style.marginBottom = "5px";
                
                            // Create input field for the new point
                            const newPointInput = document.createElement("input");
                            newPointInput.type = "text";
                            newPointInput.className = "desc-point";
                            newPointInput.value = textarea.value;
                            newPointInput.style.flexGrow = "1";
                            newPointInput.style.marginRight = "8px";
                            newPointInput.oninput = () => updatePreview(type, id);
                
                            // Create ❌ remove button
                            const removeButton = document.createElement("button");
                            removeButton.textContent = "❌";
                            removeButton.className = "remove-point";
                            removeButton.style.background = "none";
                            removeButton.style.border = "none";
                            removeButton.style.cursor = "pointer";
                            removeButton.style.fontSize = "16px";
                            removeButton.style.color = "red";
                
                            // Remove point from both input and preview sections
                            removeButton.addEventListener("click", () => {
                                newPointItem.remove();
                                newPreviewPoint.remove();
                                updatePreview(type, id);
                            });
                
                            // Append elements
                            newPointItem.appendChild(newPointInput);
                            newPointItem.appendChild(removeButton);
                            pointsList.appendChild(newPointItem);
                
                            // Add corresponding preview point
                            const newPreviewPoint = document.createElement("li");
                            newPreviewPoint.textContent = textarea.value;
                            previewPoints.appendChild(newPreviewPoint);
                
                            // Clear textarea after adding the point
                            textarea.value = "";
                        }
                    });
                }
                
                else {
                    const inputTitle = subsection.querySelector("input[type='text']");
                    const startDate = subsection.querySelector(".start-date");
                    const endDate = subsection.querySelector(".end-date");
                    const textarea = subsection.querySelector("textarea");
                    const pointsList = subsection.querySelector(".points");
                    const addPointButton = subsection.querySelector(".add-point");
                    const removeSubsectionButton = subsection.querySelector(".remove-subsection");

                    const previewHeader = previewSubsection.querySelector(".subsection-header span");
                    const previewTitle = previewSubsection.querySelector(".project-title");
                    const previewPoints = previewSubsection.querySelector(".description-list");

                    inputTitle.addEventListener("input", () => {
                        previewTitle.textContent = inputTitle.value || "Project Title";
                    });

                    const updateDates = () => {
                        const start = startDate.value ? startDate.value : "Start Month, Year";
                        const end = endDate.value ? endDate.value: "End Month, Year";
                        previewHeader.textContent = `${start} - ${end}`;
                    };

                    startDate.addEventListener("input", updateDates);
                    endDate.addEventListener("input", updateDates);

                    addPointButton.addEventListener("click", () => {
                        if (textarea.value.trim() !== "") {
                            // Create a new list item
                            const newPointItem = document.createElement("li");
                            newPointItem.style.display = "flex";
                            newPointItem.style.alignItems = "center";
                            newPointItem.style.justifyContent = "space-between";
                            newPointItem.style.marginBottom = "5px";

                            // Create input field for the new point
                            const newPointInput = document.createElement("input");
                            newPointInput.type = "text";
                            newPointInput.className = "desc-point";
                            newPointInput.value = textarea.value;  // Set the value from the textarea
                            newPointInput.style.flexGrow = "1";
                            newPointInput.style.marginRight = "8px";
                            newPointInput.oninput = () => updatePreview(type, id);

                            // Create ❌ remove button
                            const removeButton = document.createElement("button");
                            removeButton.textContent = "❌";
                            removeButton.className = "remove-point";
                            removeButton.style.background = "none";
                            removeButton.style.border = "none";
                            removeButton.style.cursor = "pointer";
                            removeButton.style.fontSize = "16px";
                            removeButton.style.color = "red";

                            // Remove point from both input and preview sections
                            removeButton.addEventListener("click", () => {
                                newPointItem.remove();
                                newPreviewPoint.remove();
                                updatePreview(type, id);
                            });

                            // Append elements
                            newPointItem.appendChild(newPointInput);
                            newPointItem.appendChild(removeButton);
                            pointsList.appendChild(newPointItem);

                            // Add corresponding preview point
                            const newPreviewPoint = document.createElement("li");
                            newPreviewPoint.textContent = textarea.value;
                            previewPoints.appendChild(newPreviewPoint);

                            // Clear textarea after adding the point
                            textarea.value = "";
                        }
                    });

                }
                
            };

            // Assign buttons to the function with respective section IDs
            document.getElementById("addEducationSubsection").addEventListener("click", () => {
                addSubsection("educationSection", "previewEducation", "education");
            });

            document.getElementById("addProjectSubsection").addEventListener("click", () => {
                addSubsection("projectSection", "previewProject", "projects");
            });

            document.getElementById("addExperienceSubsection").addEventListener("click", () => {
                addSubsection("experienceSection", "previewExperience", "experiences");
            });

            const addSkill = () => {
                const skillsList = document.getElementById("skillsList");
                const skillInput = document.getElementById("skillInput");
                const skillValue = skillInput.value.trim();
            
                if (skillValue !== "") {
                    // Create list item for input side
                    const newSkill = document.createElement("li");
                    newSkill.textContent = skillValue + " ";
            
                    // Dropdown for skill level selection
                    const progressInput = document.createElement("select");
                    progressInput.className = "progress-input";
                    progressInput.innerHTML = `
                        <option value="0">0 - Poor</option>
                        <option value="25">25 - Satisfactory</option>
                        <option value="50" selected>50 - Average</option>
                        <option value="75">75 - Very Good</option>
                        <option value="100">100 - Excellent</option>
                    `;
            
                    newSkill.appendChild(progressInput);
            
                    // Remove button
                    const removeButton = document.createElement("button");
                    removeButton.textContent = "Remove";
                    removeButton.className = "remove-button";
                    newSkill.appendChild(removeButton);
            
                    skillsList.appendChild(newSkill);
            
                    // Add skill to preview side
                    const previewSkills = document.getElementById("previewSkills");
                    const newPreviewSkill = document.createElement("li");
                    newPreviewSkill.textContent = skillValue;
            
                    // Progress bar container
                    const progressBarContainer = document.createElement("div");
                    progressBarContainer.className = "progress-bar-container";
            
                    // Progress bar
                    const progressBar = document.createElement("div");
                    progressBar.className = "progress-bar";
                    progressBar.style.width = `${progressInput.value}%`;
                    progressBarContainer.appendChild(progressBar);
            
                    // Progress label
                    const progressLabel = document.createElement("span");
                    progressLabel.className = "progress-label";
                    progressLabel.textContent = getSkillLabel(progressInput.value);
                    progressBarContainer.appendChild(progressLabel);
            
                    newPreviewSkill.appendChild(progressBarContainer);
                    previewSkills.appendChild(newPreviewSkill);
            
                    // Sync changes between input and preview
                    progressInput.addEventListener("change", () => {
                        progressBar.style.width = `${progressInput.value}%`;
                        progressLabel.textContent = getSkillLabel(progressInput.value);
                    });
            
                    // Remove skill functionality
                    removeButton.addEventListener("click", () => {
                        skillsList.removeChild(newSkill);
                        previewSkills.removeChild(newPreviewSkill);
                    });
            
                    skillInput.value = ""; // Clear input field
                }
            };
            
            // Function to map percentage to labels
            const getSkillLabel = (value) => {
                const labels = {
                    "0": "Poor",
                    "25": "Satisfactory",
                    "50": "Average",
                    "75": "Very Good",
                    "100": "Excellent"
                };
                return labels[value] || "Unknown";
            };
            
            // Event listener for add button
            document.getElementById("addSkillButton").addEventListener("click", addSkill);
            
        });

        document.addEventListener("DOMContentLoaded", () => {
            const skillsList = document.getElementById("skillsList");
            const previewSkills = document.getElementById("previewSkills");

            skillsList.addEventListener("click", (event) => {
                if (event.target.classList.contains("addSkillToPreview")) {
                    const skillItem = event.target.parentElement;
                    const skillName = skillItem.childNodes[0].nodeValue.trim(); // Get only the text node for the skill name
                    const progressInput = skillItem.querySelector(".progress-input");
                    const progressValue = progressInput.value;

                    // Hide the "Add" button after the skill is added
                    event.target.style.display = "none";

                    // Create a new skill in the preview section
                    const previewSkill = document.createElement("li");
                    previewSkill.textContent = skillName;

                    const progressBarContainer = document.createElement("div");
                    progressBarContainer.className = "progress-bar-container";

                    const progressBar = document.createElement("div");
                    progressBar.className = "progress-bar";
                    progressBar.style.width = `${progressValue}%`;
                    progressBarContainer.appendChild(progressBar);

                    previewSkill.appendChild(progressBarContainer);
                    previewSkills.appendChild(previewSkill);

                    // Sync changes to the progress bar with the input field
                    progressInput.addEventListener("change", () => {
                        progressBar.style.width = `${progressInput.value}%`;
                        progressLabel.textContent = progressInput.options[progressInput.selectedIndex].text; // Show text like '50 - Average'
                    });
                    
                    // Create and add remove button to the skill item in the input section
                    const removeButton = document.createElement("button");
                    removeButton.className = "remove-button";
                    removeButton.textContent = "Remove";
                    skillItem.appendChild(removeButton);

                    removeButton.addEventListener("click", () => {
                        // Remove the skill from the preview section
                        previewSkill.remove();
                        // Show the "Add" button again in the input section
                        event.target.style.display = "inline-block";
                    });
                }
            });
        });
        
        function updatePreview(type, id) {
            const subsection = document.getElementById(`${type}-${id}`);
            const previewSection = document.getElementById(`preview${capitalizeFirstLetter(type)}`);

            if (!subsection || !previewSection) {
                console.error("Missing input or preview section.");
                return;
            }

            let previewSubsection = document.getElementById(`preview-${type}-${id}`);

            // If preview subsection does not exist, create it
            if (!previewSubsection) {
                previewSubsection = document.createElement("div");
                previewSubsection.className = "preview-subsection";
                previewSubsection.id = `preview-${type}-${id}`;

                if (type === "project") {
                    // ✅ Add space above dynamically added project subsections
                    previewSubsection.style.marginTop = "px";
                }

                previewSection.appendChild(previewSubsection);
            }

            if (type === "education") {
                const institution = document.getElementById(`institution-${id}`).value || "Institution Name";
                const degree = document.getElementById(`degree-${id}`).value || "Degree";
                const field = document.getElementById(`field-${id}`).value || "Field of Study";
                const startDate = document.getElementById(`start-${id}`).value || "Start Date";
                const endDate = document.getElementById(`end-${id}`).value || "End Date";

                const descriptionArray = getDescriptionList(id);

                // Render description as a list of bullet points
                const descriptionList = descriptionArray.map(point => `<li>${point}</li>`).join("");
                console.log("Description List HTML:", descriptionList);

                previewSubsection.innerHTML = `
                    <div class="subsection-header">
                        <span>${startDate} - ${endDate}</span>
                        <div class="education-details">
                            <h4 class="degree-title"><b>${degree} (${field}), ${institution}</b></h4>
                            <ul class="description-list">
                                ${descriptionList}
                            </ul>
                        </div>
                    </div>
                `;
            }


            else if (type === "experience") {
                const role = document.getElementById(`role-${id}`).value || "Role";
                const company = document.getElementById(`company-${id}`).value || "Company Name";
                const startDate = document.getElementById(`start-${id}`).value || "Start Date";
                const endDate = document.getElementById(`end-${id}`).value || "End Date";

                // Fetch updated description dynamically
                const descriptionArray = getDescriptionList(id).map(point => `<li>${point}</li>`).join("");

                previewSubsection.innerHTML = `
                    <div class="subsection-header">
                        <span>${startDate} - ${endDate}</span>
                        <div class="experience-details">
                            <h4 class="job-title"><b>${role}</b></h4>
                            <p class="company-name">${company}</p>
                            <ul class="description-list">
                                ${descriptionArray}
                            </ul>
                        </div>
                    </div>
                `;
            } else if (type === "project") {
                const title = document.getElementById(`title-${id}`).value || "Project Title";
                const startDate = document.getElementById(`start-${id}`).value || "Start Date";
                const endDate = document.getElementById(`end-${id}`).value || "End Date";

                // Fetch updated description dynamically
                const descriptionArray = getDescriptionList(id).map(point => `<li>${point}</li>`).join("");

                previewSubsection.innerHTML = `
                    <div class="subsection-header">
                        <span >${startDate} - ${endDate}</span>
                        <div class="project-details">
                            <h4 class="project-title">${title}</h4>
                            <ul class="description-list">
                                ${descriptionArray}
                            </ul>
                        </div>
                    </div>
                `;
            }
        }



        // Helper function to fetch description points dynamically
        function getDescriptionList(id) {
            const descriptionArray = [];

            // Select all list items inside the description list
            const descriptionItems = document.querySelectorAll(`#desc-list-${id} li`);

            console.log("Description Items:", descriptionItems);

            descriptionItems.forEach(item => {
                // Strictly select only the input field inside the list item
                const inputField = item.querySelector("input.desc-point");

                console.log("Input Field:", inputField);


                // Store only the input text and completely ignore other elements (like ❌ button)
                if (inputField && inputField.value.trim().length > 0) {
                    descriptionArray.push(inputField.value.trim());  // ✅ Stores only input text
                }
            });
            console.log("Description Array:", descriptionArray);

            return descriptionArray;
        }

        // Capitalize first letter of section type
        function capitalizeFirstLetter(string) {
            return string.charAt(0).toUpperCase() + string.slice(1);
        }

        document.addEventListener("DOMContentLoaded", () => {
            // Ensure all description inputs trigger updatePreview on change
            document.querySelectorAll(".desc-point").forEach(input => {
                input.addEventListener("input", function () {
                    const id = this.closest(".subsection").id.split("-")[1]; // Extract experience/project ID
                    const sectionType = this.closest(".subsection").id.split("-")[0]; // Extract section type
                    updatePreview(sectionType, id);
                });
            });
        });

        function commitChanges(sectionType, id) {
            const subsection = document.getElementById(`${sectionType}-${id}`);

            if (!subsection) {
                console.error(`${sectionType} section not found for ID: ${id}`);
                return;
            }

            // Collect updated data
            let updatedData = {};

            if (sectionType === "experience") {
                updatedData = {
                    role: subsection.querySelector(".role")?.value || "",
                    company_name: subsection.querySelector(".company")?.value || "",
                    start_date: subsection.querySelector(".start-date")?.value || "",
                    end_date: subsection.querySelector(".end-date")?.value || "",
                    description: getDescriptionList(id)  // Get description list dynamically
                };
            } else if (sectionType === "project") {
                updatedData = {
                    title: subsection.querySelector(".title")?.value || "",
                    start_date: subsection.querySelector(".start-date")?.value || "",
                    end_date: subsection.querySelector(".end-date")?.value || "",
                    description: getDescriptionList(id)
                };
            } else if (sectionType === "education") {
                updatedData = {
                    institution_name: subsection.querySelector(".institution")?.value || "",
                    degree: subsection.querySelector(".degree")?.value || "",
                    field_of_study: subsection.querySelector(".field-of-study")?.value || "",
                    start_date: subsection.querySelector(".start-date")?.value || "",
                    end_date: subsection.querySelector(".end-date")?.value || "",
                    description: getDescriptionList(id)
                };
            }

            console.log(`🟢 Sending update request for ${sectionType} ${id}:`, updatedData);

            fetch(`/update_${sectionType}/${id}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(updatedData)
            })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(errData => {
                        throw new Error(errData.message || `Failed to update ${sectionType}.`);
                    });
                }
                return response.json();
            })
            .then(updatedData => {
                console.log(`🟢 ${sectionType} updated successfully:`, updatedData);
                updatePreview(sectionType, id);
                alert(`${sectionType.charAt(0).toUpperCase() + sectionType.slice(1)} updated successfully!`);
            })
            .catch(error => {
                console.error(`🔴 Error updating ${sectionType}:`, error);
                alert(`Error updating ${sectionType}. ${error.message}`);
            });
        }

        function removeEntry(sectionType, id) {
            if (!confirm(`Are you sure you want to delete this ${sectionType}?`)) return;

            // Remove from input section
            const inputSubsection = document.getElementById(`${sectionType}-${id}`);
            if (inputSubsection) {
                inputSubsection.remove();
            }

            // Remove from preview section
            const previewSubsection = document.getElementById(`preview-${sectionType}-${id}`);
            if (previewSubsection) {
                previewSubsection.remove();
            }

            // Send delete request to Flask
            fetch(`/delete_${sectionType}/${id}`, {
                method: 'DELETE',
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`Failed to delete ${sectionType}.`);
                }
                return response.json();
            })
            .then(data => {
                console.log(`🟢 ${sectionType} deleted successfully:`, data);
                alert(`${sectionType.charAt(0).toUpperCase() + sectionType.slice(1)} deleted successfully!`);
            })
            .catch(error => {
                console.error(`🔴 Error deleting ${sectionType}:`, error);
                alert(`Error deleting ${sectionType}. Please try again.`);
            });
        }

        function add_entry(sectionType, subsection) {
            
            fetch("/get_student_id")
                .then(response => {
                    if (!response.ok) {
                        throw new Error("Failed to fetch student ID");
                    }
                    return response.json();
                })
                .then(data => {
                    const studentId = data.student_id;  // Extract student_id

                    if (!studentId) {
                        alert("Error: Could not retrieve Student ID.");
                        return;
                    }

                    
                    let entryData = { student_id: studentId };  

                    if (sectionType === "education") {
                        entryData = {
                            ...entryData,
                            institution_name: subsection.querySelector(".institution")?.value || "",
                            degree: subsection.querySelector(".degree")?.value || "",
                            field_of_study: subsection.querySelector(".field-of-study")?.value || "",
                            start_date: subsection.querySelector(".start-date")?.value || "",
                            end_date: subsection.querySelector(".end-date")?.value || "",
                            description: Array.from(subsection.querySelectorAll(".points li")).map(point => {
                                const input = point.querySelector(".desc-point");
                                return input ? input.value.trim() : "";
                            }).filter(point => point !== ""),
                        };
                    } else if (sectionType === "experiences") {
                        entryData = {
                            ...entryData,
                            role: subsection.querySelector(".role")?.value || "",
                            company_name: subsection.querySelector(".company")?.value || "",
                            start_date: subsection.querySelector(".start-date")?.value || "",
                            end_date: subsection.querySelector(".end-date")?.value || "",
                            description: Array.from(subsection.querySelectorAll(".points li")).map(point => {
                                const input = point.querySelector(".desc-point");
                                return input ? input.value.trim() : "";
                            }).filter(point => point !== ""),
                        };
                    } else if (sectionType === "projects") {
                        entryData = {
                            ...entryData,
                            title: subsection.querySelector("input[type='text']")?.value || "",
                            start_date: subsection.querySelector(".start-date")?.value || "",
                            end_date: subsection.querySelector(".end-date")?.value || "",
                            description: Array.from(subsection.querySelectorAll(".points li")).map(point => {
                                const input = point.querySelector(".desc-point");
                                return input ? input.value.trim() : "";
                            }).filter(point => point !== ""),

                        };
                    }

                    console.log(`🟢 Adding new ${sectionType}:`, entryData);

                    
                    let apiEndpoint = `/add_${sectionType}`;
                    if (sectionType === "education") {
                        apiEndpoint = "/add_education2";  // Use new route
                    }

                    fetch(apiEndpoint, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(entryData)
                    })

                    .then(response => {
                        if (!response.ok) {
                            return response.json().then(err => { throw new Error(err.error); });
                        }
                        return response.json();
                    })
                    .then(data => {
                        console.log(`🟢 ${sectionType} added successfully:`, data);
                        alert(`${sectionType.charAt(0).toUpperCase() + sectionType.slice(1)} added successfully!`);
                    })
                    .catch(error => {
                        console.error(`🔴 Error adding ${sectionType}:`, error);
                        alert(`Error adding ${sectionType}. Please try again.`);
                    });
                })
                .catch(error => {
                    console.error("🔴 Error fetching Student ID:", error);
                    alert("Error fetching Student ID. Please try again.");
                });
        }


        function addPoint(id, sectionType) {
            const descList = document.getElementById(`desc-list-${id}`);

            if (!descList) {
                console.error(`Description list not found for ${sectionType} ID: ${id}`);
                return;
            }

            // Create a new list item container
            const newPointItem = document.createElement("li");
            newPointItem.style.display = "flex";
            newPointItem.style.alignItems = "center";
            newPointItem.style.justifyContent = "space-between";
            newPointItem.style.marginBottom = "5px";

            // Create input field for new point
            const newPointInput = document.createElement("input");
            newPointInput.type = "text";
            newPointInput.className = "desc-point";
            newPointInput.placeholder = "Enter new point";
            newPointInput.style.flexGrow = "1";
            newPointInput.style.marginRight = "8px";
            newPointInput.oninput = () => updatePreview(sectionType, id);

            // Create ❌ remove button
            const removeButton = document.createElement("button");
            removeButton.textContent = "❌";
            removeButton.className = "remove-point";
            removeButton.style.background = "none";
            removeButton.style.border = "none";
            removeButton.style.cursor = "pointer";
            removeButton.style.fontSize = "16px";
            removeButton.style.color = "red";
            removeButton.onclick = () => removePoint(removeButton, id, sectionType);

            // Append input and button inside the list item
            newPointItem.appendChild(newPointInput);
            newPointItem.appendChild(removeButton);
            descList.appendChild(newPointItem);
        }

        function removePoint(button, id, sectionType) {
            const pointItem = button.parentElement; // Get the <li> element
            const descList = document.getElementById(`desc-list-${id}`);
            
            if (!descList || !pointItem) return;

            // Remove from input section
            descList.removeChild(pointItem);

            // Update the preview dynamically
            updatePreview(sectionType, id);
        }