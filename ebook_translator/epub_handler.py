"""
EBook File Handling Module
"""
import hashlib
from bs4 import BeautifulSoup
from ebooklib import epub
import ebooklib


class EBookHandler:
    """Handle EBook file reading, writing and content extraction"""
    
    def __init__(self):
        pass
    
    def is_document_item(self, item):
        """Check if item is a document item"""
        return item.get_type() == ebooklib.ITEM_DOCUMENT
    
    def is_style_item(self, item):
        """Check if item is a style item"""
        return item.get_type() == ebooklib.ITEM_STYLE
    
    def is_image_item(self, item):
        """Check if item is an image item"""
        return item.get_type() == ebooklib.ITEM_IMAGE
    
    def read_epub(self, filepath):
        """Read EPUB file"""
        return epub.read_epub(filepath)
    
    def get_file_hash(self, filepath):
        """Calculate MD5 hash of file"""
        with open(filepath, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def extract_text_from_html(self, html_content):
        """Extract text content from HTML"""
        soup = BeautifulSoup(html_content, 'html.parser')

        # Debug: Check paragraph count before merge
        p_count_before = len(soup.find_all('p'))
        #print(f"DEBUG: Paragraphs before merge: {p_count_before}")
        
        # Preprocess: Fix fragmented paragraphs from PDF conversion
        self._merge_fragmented_text(soup)

        # Debug: Check paragraph count after merge
        p_count_after = len(soup.find_all('p'))
        #print(f"DEBUG: Paragraphs after merge: {p_count_after} (Merged: {p_count_before - p_count_after})")
        
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Instead of flattening text, we extract by blocks to preserve the merged paragraphs
        # Identify block elements that contain text
        target_tags = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'div']
        extracted_lines = []
        
        # Use find_all to get elements in document order
        for element in soup.find_all(target_tags):
            # Optimization: Skip elements that are purely containers for other target tags
            # e.g. If a <div> contains <p>s, we process the <p>s, not the <div>
            if element.name in ['div', 'li'] and element.find(target_tags):
                continue
                
            # Get text for this block, normalizing whitespace
            # This turns: "High \n Lower \n Baseline." into "High Lower Baseline."
            text = " ".join(element.get_text().split())
            
            if text:
                extracted_lines.append(text)
        
        # Fallback: if no block structure found, use simple text extraction
        if not extracted_lines:
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            return '\n'.join(line for line in lines if line)
            
        return '\n'.join(extracted_lines)
    
    def get_document_items(self, book):
        """Get all document items from EPUB book"""
        items = list(book.get_items())
        doc_items = []
        
        for item in items:
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                doc_items.append(item)
        
        return items, doc_items
    
    def create_new_book(self, original_book, target_lang='zh'):
        """Create a new EPUB book with metadata from original"""
        new_book = epub.EpubBook()
        
        new_book.set_identifier(
            original_book.get_metadata('DC', 'identifier')[0][0] 
            if original_book.get_metadata('DC', 'identifier') 
            else 'id123456'
        )
        new_book.set_title(
            original_book.get_metadata('DC', 'title')[0][0] 
            if original_book.get_metadata('DC', 'title') 
            else 'Translated Book'
        )
        new_book.set_language(target_lang)
        
        authors = original_book.get_metadata('DC', 'creator')
        if authors:
            for author in authors:
                new_book.add_author(author[0])
        
        return new_book
    
    def add_item_to_book(self, book, item):
        """Add item to EPUB book"""
        book.add_item(item)
    
    def create_html_item(self, title, file_name, content, lang='zh'):
        """Create an EpubHtml item"""
        new_item = epub.EpubHtml(
            title=title,
            file_name=file_name,
            lang=lang
        )
        if isinstance(content, str):
            content = content.encode('utf-8')
        new_item.set_content(content)
        return new_item
    
    def items_to_data(self, items):
        """
        Convert epub items to format-agnostic data structure
        
        Args:
            items: List of EpubHtml items
            
        Returns:
            List of dicts with item data
        """
        return [
            {
                'title': item.title,
                'file_name': item.file_name,
                'content': item.get_content().decode('utf-8', errors='ignore')
            }
            for item in items
        ]
    
    def data_to_items(self, items_data, lang='zh'):
        """
        Convert format-agnostic data structure back to epub items
        
        Args:
            items_data: List of dicts with item data
            lang: Language code for the items
            
        Returns:
            List of EpubHtml items
        """
        if not items_data:
            return []
        
        items = []
        for item_data in items_data:
            new_item = epub.EpubHtml(
                title=item_data['title'],
                file_name=item_data['file_name'],
                lang=lang
            )
            new_item.set_content(item_data['content'].encode('utf-8'))
            items.append(new_item)
        
        print(f'Restored {len(items)} translated chapters')
        return items
    
    def write_epub(self, output_path, book, translated_items):
        """Write EPUB book to file"""
        book.toc = translated_items
        
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        spine_items = ['nav'] + translated_items
        book.spine = spine_items
        
        epub.write_epub(output_path, book)
    
    def _merge_fragmented_text(self, soup):
        """
        Merge fragmented paragraphs (PDF artifacts).
        Heuristic: If a paragraph doesn't end with sentence-ending punctuation,
        merge it with the next paragraph.
        """
        ps = soup.find_all('p')
        if not ps:
            return
            
        merged_count = 0
        i = 0
        
        # Punctuation that indicates a sentence or meaningful block has ended
        # Including quotes to avoid merging dialogue lines
        sentence_endings = ('.', '?', '!', ':', ';', '。', '？', '！', '：', '；', '"', "'", '”', '’')

        while i < len(ps) - 1:
            curr_p = ps[i]
            next_p = ps[i + 1]
            
            # Check adjacency in DOM (ignoring whitespace text nodes)
            is_adjacent = False
            s = curr_p.next_sibling
            while s:
                if s is next_p:
                    is_adjacent = True
                    break
                if isinstance(s, str) and not s.strip():
                    s = s.next_sibling
                else:
                    break
            
            if not is_adjacent:
                i += 1
                continue
                
            text = curr_p.get_text(strip=True)
            
            # Merge condition: Text is empty OR does not end with sentence punctuation
            # This catches "Word" "Word" "Sentence." patterns
            if not text or not text.endswith(sentence_endings):
                # Ensure a space separator
                curr_p.append(' ')
                
                # Move contents from next_p to curr_p
                for content in list(next_p.contents):
                    curr_p.append(content)
                
                next_p.decompose()
                ps.pop(i + 1) # Remove from our processing list
                merged_count += 1
                # Don't increment i, so we can check if the merged result needs to merge again
            else:
                i += 1
        
        if merged_count > 0:
            print(f'Preprocessing: merged {merged_count} fragmented paragraph blocks')

    def translate_html_content(self, html_content, llm_translator, debug=False):
        """
        Translate HTML content by paragraphs while preserving HTML structure
        
        Strategy: Find top-level paragraph elements only (not nested ones),
        to avoid replacing parent elements that contain child elements.
        
        First tries JSON-based batch translation for better efficiency.
        Falls back to element-by-element translation if JSON fails.
        
        Args:
            html_content: HTML content string
            llm_translator: LLMTranslator instance with src_lang, dst_lang, block_size, debug settings
        
        Returns:
            Translated HTML content
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # Debug: Check paragraph count before merge
        p_count_before = len(soup.find_all('p'))
        #print(f"DEBUG: Paragraphs before merge: {p_count_before}")
        
        # Preprocess: Fix fragmented paragraphs from PDF conversion
        self._merge_fragmented_text(soup)

        # Debug: Check paragraph count after merge
        p_count_after = len(soup.find_all('p'))
        #print(f"DEBUG: Paragraphs after merge: {p_count_after} (Merged: {p_count_before - p_count_after})")
        
        # Target elements: paragraphs and headers (typically leaf nodes)
        # These are the actual content containers
        target_tags = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li']
        
        # Find ALL target elements (including nested ones)
        all_elements = soup.find_all(target_tags)
        
        # Filter: only keep elements that are direct children of main content areas
        # Avoid processing elements that are children of other target elements
        valid_elements = []
        for elem in all_elements:
            # Check if parent is also a target element (if so, skip - it's nested)
            parent = elem.parent
            is_nested = False
            while parent and parent.name and parent.name != '[document]':
                if parent.name in target_tags:
                    is_nested = True
                    break
                parent = parent.parent
            
            if not is_nested:
                text = elem.get_text(strip=True)
                if text and len(text) > 10:  # Only translate meaningful content
                    valid_elements.append((elem, text))
        
        if not valid_elements:
            # Fallback: translate entire body if no valid paragraph elements found
            text = soup.get_text()
            if len(text.strip()) > 10:
                translated = llm_translator.translate_blocks(text)
                return translated
            return html_content
        
        # Print debug info
        print(f'Found {len(valid_elements)} content blocks to translate')
        if debug:
            for idx, (elem, text) in enumerate(valid_elements):
                demo = text[:40].replace("\n", " ")
                print(f'Block {idx+1}/{len(valid_elements)}, len {len(text)}: {demo}...')
        
        # Try JSON-based batch translation if available
        if hasattr(llm_translator, 'src_lang') and llm_translator.src_lang:
            print('\nAttempting JSON-based batch translation...')
            try:
                # Prepare JSON input with unique IDs for matching
                json_elements = [
                    {'index': idx, 'text': original_text}
                    for idx, (_, original_text) in enumerate(valid_elements)
                ]
                
                # Call JSON translation method
                success, translated_elements = llm_translator.translate_json_elements(
                    json_elements, debug=llm_translator.debug
                )
                
                if success and len(translated_elements) == len(valid_elements):
                    print(f'JSON translation successful, applying {len(translated_elements)} translations')
                    translated_count = 0
                    
                    # Create a mapping from index to translated text
                    trans_map = {elem['index']: elem.get('text', '') for elem in translated_elements}
                    
                    # Apply translations using the mapping
                    for idx, (elem, _) in enumerate(valid_elements):
                        translated_text = trans_map.get(idx)
                        if translated_text:
                            try:
                                # Clear the element and set new content
                                elem.clear()
                                elem.string = translated_text
                                translated_count += 1
                            except Exception as e:
                                print(f'Error applying translation to block {idx}: {e}')
                    
                    print(f'Successfully applied {translated_count}/{len(valid_elements)} JSON translations')
                    return str(soup)
                else:
                    print(f'JSON translation validation failed (success={success}, count mismatch: {len(translated_elements)} != {len(valid_elements)})')
                    print('Falling back to element-by-element translation...')
            except Exception as e:
                print(f'JSON translation error: {e}')
                print('Falling back to element-by-element translation...')
        
        # Fallback: Translate each element individually
        print('\nUsing element-by-element translation...')
        translated_count = 0
        for elem, original_text in valid_elements:
            try:
                translated_text = llm_translator.translate_blocks(original_text)
                if translated_text:
                    # Clear the element and set new content
                    elem.clear()
                    elem.string = translated_text
                    translated_count += 1
            except Exception as e:
                print(f'Error translating block: {e}')
                # Keep original on error
        
        print(f'Successfully translated {translated_count}/{len(valid_elements)} blocks')
        return str(soup)
