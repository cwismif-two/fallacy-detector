#!/usr/bin/env python3
"""
Logical Fallacy Detector

Analyzes text for common logical fallacies and provides annotated output.
"""

import re
import sys
import argparse
from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class Fallacy:
    """Represents a detected fallacy."""
    type: str
    description: str
    patterns: List[str]
    severity: str = "medium"


@dataclass
class Detection:
    """Represents a specific fallacy detection in text."""
    fallacy_type: str
    text: str
    explanation: str
    position: int
    severity: str


class FallacyDetector:
    """Main fallacy detection engine."""
    
    def __init__(self):
        self.fallacies = self._load_fallacies()
    
    def _load_fallacies(self) -> List[Fallacy]:
        """Load fallacy definitions and patterns."""
        return [
            Fallacy(
                type="Ad Hominem",
                description="Attacking the person rather than the argument",
                patterns=[
                    r'\b(?:you\'re|you are|he\'s|she\'s|they\'re)\s+(?:stupid|idiot|fool|moron|dumb|ignorant)',
                    r'\b(?:coming from|rich coming from)\s+(?:you|someone)',
                    r'\bof course\s+(?:you|he|she|they)\s+(?:would say|think)',
                    r'\bwhat (?:do|does|would) (?:you|he|she|they) know',
                ]
            ),
            Fallacy(
                type="Straw Man",
                description="Misrepresenting someone's argument to make it easier to attack",
                patterns=[
                    r'\bso (?:what )?you\'re saying\s+(?:is|that)',
                    r'\byou (?:think|believe|want)\s+(?:that )?we should',
                    r'\baccording to (?:your|this) logic',
                ]
            ),
            Fallacy(
                type="Appeal to Authority",
                description="Using authority as evidence when the authority is not relevant",
                patterns=[
                    r'\bexperts say\b',
                    r'\bstudies show\b',
                    r'\bscience says\b',
                    r'\b(?:famous|well-known)\s+\w+\s+(?:said|says|believes)',
                ]
            ),
            Fallacy(
                type="Appeal to Emotion",
                description="Manipulating emotions rather than using valid reasoning",
                patterns=[
                    r'\bthink (?:of|about) the children',
                    r'\bhow (?:would|could) you\s+(?:feel|live with yourself)',
                    r'\b(?:imagine|picture)\s+(?:if|how)',
                    r'\bwouldn\'t you (?:want|feel)',
                ]
            ),
            Fallacy(
                type="False Dichotomy",
                description="Presenting only two options when more exist",
                patterns=[
                    r'\b(?:either|it\'s)\s+\w+\s+or\s+\w+',
                    r'\byou\'re (?:either|with)\s+\w+\s+or\s+(?:against|you\'re)',
                    r'\bif you\'re not\s+\w+,?\s+(?:then )?you\'re\s+\w+',
                ]
            ),
            Fallacy(
                type="Slippery Slope",
                description="Assuming one thing will lead to extreme consequences",
                patterns=[
                    r'\bif we (?:allow|let|permit)\s+\w+,?\s+(?:then|next)',
                    r'\bwhere (?:does|will) it (?:end|stop)',
                    r'\bthis (?:is|will be) (?:just )?the (?:beginning|start)',
                    r'\bnext thing you know',
                ]
            ),
            Fallacy(
                type="Red Herring",
                description="Introducing irrelevant information to distract",
                patterns=[
                    r'\bbut what about',
                    r'\bthe real (?:issue|problem) is',
                    r'\blet\'s (?:talk|focus) (?:about|on)',
                ]
            ),
            Fallacy(
                type="Circular Reasoning",
                description="Using the conclusion as a premise",
                patterns=[
                    r'\b(?:because|since)\s+(?:it|that)\'s\s+(?:true|the way|how)',
                    r'\b(?:it|this) is\s+\w+\s+because\s+(?:it|that)\'s\s+\w+',
                ]
            ),
            Fallacy(
                type="Hasty Generalization",
                description="Drawing broad conclusions from limited evidence",
                patterns=[
                    r'\ball\s+\w+\s+(?:are|do)',
                    r'\bevery(?:one|body)\s+(?:knows|does|is)',
                    r'\b(?:always|never)\s+(?:happens|works|fails)',
                    r'\bI (?:once |)(?:knew|met|saw)\s+\w+,?\s+(?:so|therefore)',
                ]
            ),
            Fallacy(
                type="Tu Quoque",
                description="Deflecting criticism by pointing to hypocrisy (whataboutism)",
                patterns=[
                    r'\bbut you (?:also|too)',
                    r'\bwhat about (?:when )?you',
                    r'\byou (?:did|do) the same',
                    r'\blook who\'s talking',
                ]
            ),
            Fallacy(
                type="Moving the Goalposts",
                description="Changing requirements after they've been met",
                patterns=[
                    r'\b(?:but|however|still)\s+(?:that|this)\s+(?:doesn\'t|isn\'t)',
                    r'\bnow\s+(?:show|prove|demonstrate)',
                    r'\bthat\'s not (?:enough|sufficient|good enough)',
                ]
            ),
            Fallacy(
                type="Bandwagon",
                description="Arguing something is true because it's popular",
                patterns=[
                    r'\beveryone (?:else |)(?:is|does|believes)',
                    r'\bmost people\s+(?:think|believe|agree)',
                    r'\b(?:popular|widely accepted)\s+(?:opinion|view|belief)',
                    r'\bmillions of people\s+(?:can\'t be wrong|believe)',
                ]
            ),
            Fallacy(
                type="False Equivalence",
                description="Comparing two things that aren't really comparable",
                patterns=[
                    r'\b(?:just|it\'s) like\s+(?:when|how)',
                    r'\bthe same (?:as|thing)',
                    r'\bno different (?:from|than)',
                ]
            ),
            Fallacy(
                type="Cherry Picking",
                description="Selecting only favorable evidence while ignoring the rest",
                patterns=[
                    r'\b(?:this|one|these)\s+(?:example|case|instance)\s+(?:shows|proves)',
                    r'\blook at (?:this|these)',
                    r'\bfor (?:example|instance),\s+(?:in|there)',
                ]
            ),
            Fallacy(
                type="Non Sequitur",
                description="Conclusion doesn't logically follow from the premise",
                patterns=[
                    r'\b(?:therefore|thus|hence|so),?\s+(?:we|this)',
                    r'\bthis (?:means|proves) that',
                ]
            ),
        ]
    
    def analyze(self, text: str) -> List[Detection]:
        """Analyze text for fallacies."""
        detections = []
        
        # Normalize text for analysis
        text_lower = text.lower()
        
        for fallacy in self.fallacies:
            for pattern in fallacy.patterns:
                for match in re.finditer(pattern, text_lower, re.IGNORECASE):
                    # Extract context around the match
                    start = max(0, match.start() - 50)
                    end = min(len(text), match.end() + 50)
                    context = text[start:end].strip()
                    
                    detection = Detection(
                        fallacy_type=fallacy.type,
                        text=match.group(),
                        explanation=fallacy.description,
                        position=match.start(),
                        severity=fallacy.severity
                    )
                    detections.append(detection)
        
        # Sort by position
        detections.sort(key=lambda x: x.position)
        
        return detections
    
    def annotate_text(self, text: str, detections: List[Detection]) -> str:
        """Add inline annotations to text."""
        if not detections:
            return text
        
        # Work backwards to maintain positions
        result = text
        for detection in reversed(detections):
            marker = f" [FALLACY: {detection.fallacy_type}]"
            # Find the end of the sentence/clause for insertion
            pos = detection.position + len(detection.text)
            result = result[:pos] + marker + result[pos:]
        
        return result
    
    def format_summary(self, detections: List[Detection]) -> str:
        """Format a summary table of detected fallacies."""
        if not detections:
            return "No fallacies detected."
        
        lines = []
        lines.append("\n" + "=" * 80)
        lines.append("FALLACY SUMMARY")
        lines.append("=" * 80)
        lines.append(f"{'Type':<25} {'Count':<10} {'Description'}")
        lines.append("-" * 80)
        
        # Group by type
        fallacy_counts = {}
        fallacy_descriptions = {}
        
        for detection in detections:
            fallacy_type = detection.fallacy_type
            fallacy_counts[fallacy_type] = fallacy_counts.get(fallacy_type, 0) + 1
            fallacy_descriptions[fallacy_type] = detection.explanation
        
        for fallacy_type, count in sorted(fallacy_counts.items()):
            description = fallacy_descriptions[fallacy_type]
            lines.append(f"{fallacy_type:<25} {count:<10} {description}")
        
        lines.append("=" * 80)
        lines.append(f"Total fallacies detected: {len(detections)}")
        lines.append("")
        
        return "\n".join(lines)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Detect logical fallacies in text",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fallacy_detector.py input.txt
  echo "Your text" | python fallacy_detector.py -
  python fallacy_detector.py --help
        """
    )
    
    parser.add_argument(
        'input',
        nargs='?',
        default='-',
        help='Input file (use - for stdin)'
    )
    
    parser.add_argument(
        '-a', '--annotate-only',
        action='store_true',
        help='Only show annotated text (no summary)'
    )
    
    parser.add_argument(
        '-s', '--summary-only',
        action='store_true',
        help='Only show summary (no annotated text)'
    )
    
    args = parser.parse_args()
    
    # Read input
    if args.input == '-':
        text = sys.stdin.read()
    else:
        try:
            with open(args.input, 'r', encoding='utf-8') as f:
                text = f.read()
        except FileNotFoundError:
            print(f"Error: File '{args.input}' not found.", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    
    if not text.strip():
        print("Error: No input text provided.", file=sys.stderr)
        sys.exit(1)
    
    # Analyze
    detector = FallacyDetector()
    detections = detector.analyze(text)
    
    # Output
    if not args.summary_only:
        annotated = detector.annotate_text(text, detections)
        print(annotated)
    
    if not args.annotate_only:
        summary = detector.format_summary(detections)
        print(summary)


if __name__ == "__main__":
    main()
