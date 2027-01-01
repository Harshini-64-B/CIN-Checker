const validateButton = document.getElementById("validate-btn");
const clearTextareaButton = document.getElementById("clear-textarea");
const identifiersInput = document.getElementById("identifiers");
const inputError = document.getElementById("input-error");

const resultsSection = document.getElementById("results-section");
const resultsContainer = document.getElementById("results-container");

const statusFilter = document.getElementById("status-filter");
const entityFilter = document.getElementById("entity-filter");
const cinFilters = document.getElementById("cin-filters");
const stateFilter = document.getElementById("state-filter");
const listingFilter = document.getElementById("listing-filter");
const yearFilter = document.getElementById("year-filter");
const companyFilter = document.getElementById("company-filter");

const searchInput = document.getElementById("search-input");
const clearSearchButton = document.getElementById("clear-search");
const clearFiltersButton = document.getElementById("clear-filters");

const resultsCount = document.getElementById("results-count");
const previousPageButton = document.getElementById("prev-page");
const nextPageButton = document.getElementById("next-page");
const paginationInfo = document.getElementById("pagination-info");

const RESULTS_PER_PAGE = 10;

let allResults = [];
let currentPage = 1;

// Complete state and union territory names for the dropdown.
const ALL_STATES = [
    "Andaman and Nicobar Islands",
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chandigarh",
    "Chhattisgarh",
    "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jammu and Kashmir",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Ladakh",
    "Lakshadweep",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Puducherry",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal"
];

const ALL_LISTING_STATUSES = [
    "Listed",
    "Unlisted"
];

const ALL_COMPANY_TYPES = [
    "Guarantee and Association private",
    "Guarantee and Association public",
    "Private limited foreign company incorporated in India",
    "Private limited Indian non-government company",
    "Public limited foreign company incorporated in India",
    "Public limited Indian non-government company",
    "Section 25 company",
    "State Government company",
    "Union Government company",
    "Unlimited liability private company",
    "Unlimited liability public company"
];

// Event listeners
validateButton.addEventListener("click", validateIdentifiers);

clearTextareaButton.addEventListener("click", clearTextarea);
identifiersInput.addEventListener("input", () => {
    inputError.textContent = "";
});

[
    statusFilter,
    entityFilter,
    stateFilter,
    listingFilter,
    yearFilter,
    companyFilter
].forEach(filter => {
    filter.addEventListener("change", () => {
        currentPage = 1;
        updateResults();
    });
});

searchInput.addEventListener("input", () => {
    currentPage = 1;
    updateResults();
});

clearSearchButton.addEventListener("click", clearSearch);
clearFiltersButton.addEventListener("click", clearFilters);

previousPageButton.addEventListener("click", () => changePage(-1));
nextPageButton.addEventListener("click", () => changePage(1));

// Validate submitted identifiers.
async function validateIdentifiers() {
    inputError.textContent = "";

    const identifiers = identifiersInput.value
        .split("\n")
        .map(identifier => identifier.trim())
        .filter(identifier => identifier !== "");

    if (identifiers.length === 0) {
        inputError.textContent = "Please enter at least one CIN or LLPIN.";
        return;
    }

    validateButton.disabled = true;
    validateButton.textContent = "Validating...";

    resultsSection.hidden = true;
    resultsContainer.replaceChildren();

    try {
        const response = await fetch("/api/validate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ identifiers })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        allResults = Array.isArray(data.results) ? data.results : [];

        resetAllControls();
        populateCinFilterOptions();

        resultsSection.hidden = false;

        updateCinFilterVisibility();
        updateResults();

    } catch (error) {
        inputError.textContent =
            error.message || "Unable to validate the identifiers.";

    } finally {
        validateButton.disabled = false;
        validateButton.textContent = "Validate Identifiers";
    }
}

// Display the current page of filtered results.
function updateResults() {
    updateCinFilterVisibility();

    const filteredResults = getFilteredResults();

    const totalPages = Math.max(
        1,
        Math.ceil(filteredResults.length / RESULTS_PER_PAGE)
    );

    if (currentPage > totalPages) {
        currentPage = totalPages;
    }

    const startIndex = (currentPage - 1) * RESULTS_PER_PAGE;

    const pageResults = filteredResults.slice(
        startIndex,
        startIndex + RESULTS_PER_PAGE
    );

    resultsContainer.replaceChildren();

    if (filteredResults.length === 0) {
        const emptyMessage = document.createElement("p");

        emptyMessage.className = "empty-results";

        const searchTerm = searchInput.value.trim();

        const hasActiveFilters = [
            statusFilter,
            entityFilter,
            stateFilter,
            listingFilter,
            yearFilter,
            companyFilter
        ].some(filter => filter.value !== "all");

        if (searchTerm && hasActiveFilters) {
            emptyMessage.textContent =
                "No results match your search and selected filters.";
        } else if (searchTerm) {
            emptyMessage.textContent =
                "No results match your search.";
        } else if (hasActiveFilters) {
            emptyMessage.textContent =
                "No results match the selected filters.";
        } else {
            emptyMessage.textContent =
                "No results to display.";
        }

        resultsContainer.appendChild(emptyMessage);
    } else {
        pageResults.forEach(result => {
            resultsContainer.appendChild(createResultCard(result));
        });
    }

    const showingFrom =
        filteredResults.length === 0 ? 0 : startIndex + 1;

    const showingTo = Math.min(
        startIndex + RESULTS_PER_PAGE,
        filteredResults.length
    );

    resultsCount.textContent =
        `Showing ${showingFrom}–${showingTo} of ${filteredResults.length} matching results ` +
        `(${allResults.length} total submitted)`;

    paginationInfo.textContent =
        `Page ${currentPage} of ${totalPages}`;

    previousPageButton.disabled = currentPage <= 1;
    nextPageButton.disabled = currentPage >= totalPages;
}

// Apply the selected filters and search term.
function getFilteredResults() {
    const selectedStatus = statusFilter.value;
    const selectedEntity = entityFilter.value;
    const selectedState = stateFilter.value;
    const selectedListing = listingFilter.value;
    const selectedYear = yearFilter.value;
    const selectedCompany = companyFilter.value;

    const searchTerm = searchInput.value.trim().toUpperCase();

    return allResults.filter(result => {
        const validation = result.validation || {};
        const decoded = result.decoded || {};

        const entityType = validation.entity_type || "";

        if (selectedStatus === "valid" && !validation.is_valid) {
            return false;
        }

        if (selectedStatus === "invalid" && validation.is_valid) {
            return false;
        }

        if (selectedEntity !== "all" && entityType !== selectedEntity) {
            return false;
        }

        if (selectedState !== "all" && decoded.state !== selectedState) {
            return false;
        }

        if (
            selectedListing !== "all" &&
            decoded.listing_status !== selectedListing
        ) {
            return false;
        }

        if (
            selectedYear !== "all" &&
            String(decoded.incorporation_year) !== selectedYear
        ) {
            return false;
        }

        if (
            selectedCompany !== "all" &&
            decoded.company_type !== selectedCompany
        ) {
            return false;
        }

        if (searchTerm) {
            const identifier = String(
                result.input || validation.identifier || ""
            ).toUpperCase();

            if (!identifier.includes(searchTerm)) {
                return false;
            }
        }

        return true;
    });
}

// Create an individual result card.
function createResultCard(result) {
    const card = document.createElement("article");
    card.className = "result-card";

    const validation = result.validation || {};

    const identifier = result.input ||
        validation.identifier ||
        "Unknown identifier";

    const heading = document.createElement("h3");

    // Highlight the matching search text in the identifier.
    highlightSearchMatch(heading, identifier);

    const status = document.createElement("p");

    status.className = validation.is_valid ? "valid" : "invalid";

    status.textContent = validation.is_valid
        ? "Valid format"
        : "Invalid format";

    const message = document.createElement("p");
    message.textContent = validation.message || "";

    card.append(heading, status, message);

    if (
        Array.isArray(validation.errors) &&
        validation.errors.length > 0
    ) {
        const errorList = document.createElement("ul");
        errorList.className = "validation-errors";

        validation.errors.forEach(error => {
            const item = document.createElement("li");
            item.textContent = error;
            errorList.appendChild(item);
        });

        card.appendChild(errorList);
    }

    if (result.decoded) {
        const details = document.createElement("div");
        details.className = "decoded-details";

        Object.entries(result.decoded).forEach(([key, value]) => {
            if (key === "identifier_type") {
                return;
            }

            const detail = document.createElement("p");

            detail.textContent =
                `${formatLabel(key)}: ${value}`;

            details.appendChild(detail);
        });

        card.appendChild(details);
    }

    if (
        validation.is_valid &&
        validation.entity_type === "LLPIN"
    ) {
        const mcaLink = document.createElement("a");

        mcaLink.href =
            "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html";

        mcaLink.target = "_blank";
        mcaLink.rel = "noopener noreferrer";

        mcaLink.textContent =
            "Refer to MCA for LLP registration details";

        card.appendChild(mcaLink);
    }

    return card;
}

// Highlight every occurrence of the search term in an identifier.
function highlightSearchMatch(element, identifier) {
    const searchTerm = searchInput.value.trim();

    if (!searchTerm) {
        element.textContent = identifier;
        return;
    }

    const escapedTerm = searchTerm.replace(
        /[.*+?^${}()|[\]\\]/g,
        "\\$&"
    );

    const regex = new RegExp(`(${escapedTerm})`, "gi");

    const parts = identifier.split(regex);

    parts.forEach(part => {
        if (part.toUpperCase() === searchTerm.toUpperCase()) {
            const mark = document.createElement("mark");
            mark.className = "search-highlight";
            mark.textContent = part;

            element.appendChild(mark);
        } else {
            element.appendChild(document.createTextNode(part));
        }
    });
}

// Populate CIN filter dropdowns.
function populateCinFilterOptions() {
    const currentYear = new Date().getFullYear();

    const allYears = [];

    for (let year = currentYear; year >= 1850; year--) {
        allYears.push(String(year));
    }

    populateSelect(stateFilter, "All states", ALL_STATES);
    populateSelect(
        listingFilter,
        "All listing statuses",
        ALL_LISTING_STATUSES
    );
    populateSelect(yearFilter, "All years", allYears);
    populateSelect(
        companyFilter,
        "All company types",
        ALL_COMPANY_TYPES
    );
}

// Populate a select element with options.
function populateSelect(selectElement, defaultLabel, values) {
    selectElement.replaceChildren();

    const defaultOption = document.createElement("option");

    defaultOption.value = "all";
    defaultOption.textContent = defaultLabel;

    selectElement.appendChild(defaultOption);

    values.forEach(value => {
        const option = document.createElement("option");

        option.value = value;
        option.textContent = value;

        selectElement.appendChild(option);
    });
}

// Show CIN-specific filters only when appropriate.
function updateCinFilterVisibility() {
    const hasCinResults = allResults.some(result =>
        result.validation &&
        result.validation.entity_type === "CIN"
    );

    const shouldShow =
        hasCinResults && entityFilter.value !== "LLPIN";

    cinFilters.hidden = !shouldShow;

    if (!shouldShow) {
        stateFilter.value = "all";
        listingFilter.value = "all";
        yearFilter.value = "all";
        companyFilter.value = "all";
    }
}

// Clear only the textarea.
function clearTextarea() {
    identifiersInput.value = "";
    inputError.textContent = "";
    identifiersInput.focus();
}

// Clear only the search field.
function clearSearch() {
    searchInput.value = "";
    currentPage = 1;
    updateResults();
}

// Clear filters without clearing the search field.
function clearFilters() {
    statusFilter.value = "all";
    entityFilter.value = "all";
    stateFilter.value = "all";
    listingFilter.value = "all";
    yearFilter.value = "all";
    companyFilter.value = "all";

    currentPage = 1;
    updateResults();
}

// Reset all controls when a new batch is submitted.
function resetAllControls() {
    statusFilter.value = "all";
    entityFilter.value = "all";
    stateFilter.value = "all";
    listingFilter.value = "all";
    yearFilter.value = "all";
    companyFilter.value = "all";

    searchInput.value = "";

    currentPage = 1;
}

// Navigate between result pages.
function changePage(direction) {
    currentPage += direction;
    updateResults();

    // Keep the pagination area in view after changing pages.
    document.querySelector(".pagination").scrollIntoView({
        behavior: "auto",
        block: "nearest"
    });
}

// Convert object keys into readable labels.
function formatLabel(key) {
    return key
        .replace(/_/g, " ")
        .replace(/\b\w/g, char => char.toUpperCase());
}