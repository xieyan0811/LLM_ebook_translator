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
        
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    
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
    
    def translate_html_content(self, html_content, translate_func):
        """
        Translate HTML content while preserving HTML structure
        
        Args:
            html_content: HTML content string
            translate_func: Function that takes text and returns translated text
        
        Returns:
            Translated HTML content
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        text_blocks = []
        for element in soup.find_all(text=True):
            if element.parent.name not in ['script', 'style']:
                text = element.strip()
                if text and len(text) > 5:
                    text_blocks.append(element)
        
        if not text_blocks:
            return html_content
        
        # Join all text with separator
        all_text = '\n---\n'.join([elem.strip() for elem in text_blocks])
        
        # Translate
        translated_text = translate_func(all_text)
        
        # Split back
        translated_blocks = translated_text.split('\n---\n')
        
        # Replace original text with translated text
        for i, element in enumerate(text_blocks):
            if i < len(translated_blocks):
                element.replace_with(translated_blocks[i])
        
        return str(soup)
