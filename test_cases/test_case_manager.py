"""
Test Case Manager
Manages test cases including loading, saving, and filtering.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class TestCase(BaseModel):
    """Model for a single test case"""
    id: str
    name: str
    question: str
    expected_answer: str = ""
    contexts: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    thresholds: Dict[str, float] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    enabled: bool = True


class TestCaseManager:
    """
    Manages test cases for the RAG testing framework.
    
    Features:
    - Load/save test cases from/to JSON files
    - Filter test cases by ID, tags, or criteria
    - Support numbered test case execution
    - Test case validation
    """
    
    def __init__(self, config):
        """
        Initialize Test Case Manager
        
        Args:
            config: TestConfig object with configuration settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.test_case_dir = Path(config.test_case_dir)
        self.test_case_dir.mkdir(parents=True, exist_ok=True)
        
        # In-memory storage
        self.test_cases: Dict[str, TestCase] = {}
        
        # Load existing test cases
        self._load_test_cases()
    
    def _load_test_cases(self):
        """Load all test cases from the test case directory"""
        self.logger.info(f"Loading test cases from {self.test_case_dir}")
        
        test_case_files = list(self.test_case_dir.glob("*.json"))
        
        for file_path in test_case_files:
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    
                # Handle both single test case and list of test cases
                if isinstance(data, list):
                    for tc_data in data:
                        test_case = TestCase(**tc_data)
                        self.test_cases[test_case.id] = test_case
                else:
                    test_case = TestCase(**data)
                    self.test_cases[test_case.id] = test_case
                    
                self.logger.debug(f"Loaded test cases from {file_path.name}")
                
            except Exception as e:
                self.logger.error(f"Error loading test case file {file_path}: {str(e)}")
        
        self.logger.info(f"Loaded {len(self.test_cases)} test cases")
    
    def get_test_cases(
        self,
        test_case_ids: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        enabled_only: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get test cases based on filters.
        
        Args:
            test_case_ids: Specific test case IDs to retrieve
            tags: Filter by tags
            enabled_only: Only return enabled test cases
            
        Returns:
            List of test case dictionaries
        """
        filtered_cases = []
        
        for tc_id, test_case in self.test_cases.items():
            # Skip disabled test cases if required
            if enabled_only and not test_case.enabled:
                continue
            
            # Filter by IDs
            if test_case_ids and tc_id not in test_case_ids:
                continue
            
            # Filter by tags
            if tags and not any(tag in test_case.tags for tag in tags):
                continue
            
            filtered_cases.append(test_case.dict())
        
        return filtered_cases
    
    def get_test_cases_by_range(
        self,
        start: int = 1,
        end: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Get test cases by numbered range.
        
        Args:
            start: Starting number (1-indexed)
            end: Ending number (inclusive, optional)
            
        Returns:
            List of test case dictionaries
        """
        all_cases = list(self.test_cases.values())
        
        # Sort by ID for consistent ordering
        all_cases.sort(key=lambda x: x.id)
        
        # Apply range filter
        if end is None:
            end = len(all_cases)
        
        # Convert to 0-indexed
        start_idx = max(0, start - 1)
        end_idx = min(len(all_cases), end)
        
        return [tc.dict() for tc in all_cases[start_idx:end_idx]]
    
    def add_test_case(self, test_case: Dict[str, Any]) -> bool:
        """
        Add a new test case.
        
        Args:
            test_case: Test case dictionary
            
        Returns:
            True if successful
        """
        try:
            tc = TestCase(**test_case)
            self.test_cases[tc.id] = tc
            self._save_test_case(tc)
            self.logger.info(f"Added test case: {tc.id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding test case: {str(e)}")
            return False
    
    def add_test_cases_batch(self, test_cases: List[Dict[str, Any]]) -> int:
        """
        Add multiple test cases.
        
        Args:
            test_cases: List of test case dictionaries
            
        Returns:
            Number of successfully added test cases
        """
        count = 0
        for tc_data in test_cases:
            if self.add_test_case(tc_data):
                count += 1
        
        return count
    
    def update_test_case(self, test_case_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update an existing test case.
        
        Args:
            test_case_id: ID of the test case to update
            updates: Dictionary of fields to update
            
        Returns:
            True if successful
        """
        if test_case_id not in self.test_cases:
            self.logger.error(f"Test case not found: {test_case_id}")
            return False
        
        try:
            tc = self.test_cases[test_case_id]
            tc_dict = tc.dict()
            tc_dict.update(updates)
            
            updated_tc = TestCase(**tc_dict)
            self.test_cases[test_case_id] = updated_tc
            self._save_test_case(updated_tc)
            
            self.logger.info(f"Updated test case: {test_case_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating test case: {str(e)}")
            return False
    
    def delete_test_case(self, test_case_id: str) -> bool:
        """
        Delete a test case.
        
        Args:
            test_case_id: ID of the test case to delete
            
        Returns:
            True if successful
        """
        if test_case_id in self.test_cases:
            del self.test_cases[test_case_id]
            self.logger.info(f"Deleted test case: {test_case_id}")
            return True
        
        return False
    
    def _save_test_case(self, test_case: TestCase):
        """Save a single test case to file"""
        file_path = self.test_case_dir / f"{test_case.id}.json"
        
        with open(file_path, 'w') as f:
            json.dump(test_case.dict(), f, indent=2)
    
    def export_test_cases(self, output_path: Path):
        """
        Export all test cases to a single JSON file.
        
        Args:
            output_path: Path to the output file
        """
        all_cases = [tc.dict() for tc in self.test_cases.values()]
        
        with open(output_path, 'w') as f:
            json.dump(all_cases, f, indent=2)
        
        self.logger.info(f"Exported {len(all_cases)} test cases to {output_path}")
    
    def import_test_cases(self, input_path: Path) -> int:
        """
        Import test cases from a JSON file.
        
        Args:
            input_path: Path to the input file
            
        Returns:
            Number of imported test cases
        """
        try:
            with open(input_path, 'r') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                return self.add_test_cases_batch(data)
            else:
                return 1 if self.add_test_case(data) else 0
                
        except Exception as e:
            self.logger.error(f"Error importing test cases: {str(e)}")
            return 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about test cases.
        
        Returns:
            Dictionary with statistics
        """
        total = len(self.test_cases)
        enabled = len([tc for tc in self.test_cases.values() if tc.enabled])
        disabled = total - enabled
        
        # Count by tags
        tag_counts = {}
        for tc in self.test_cases.values():
            for tag in tc.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        return {
            "total_test_cases": total,
            "enabled": enabled,
            "disabled": disabled,
            "tags": tag_counts
        }
