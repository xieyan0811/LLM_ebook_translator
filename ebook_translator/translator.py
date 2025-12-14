"""
EBook Translation Core Functionality Module
"""
import os
import traceback

from .epub_handler import EBookHandler
from .llm_translator import LLMTranslator
from .progress_manager import ProgressManager


class EBookTranslator:
    """Orchestrate EBook translation using LLM"""
    
    def __init__(self, api_key, api_base='https://api.openai.com/v1', model_name='gpt-4o-mini'):
        self.llm_translator = LLMTranslator(api_key, api_base, model_name)
        self.ebook_handler = EBookHandler()
        self.model_name = model_name
    
    def translate(self, input_path, output_path, block_size=4096, test=False, 
                      debug=False, resume=True, dst_lang='Chinese'):
        """Translate EPUB file (supports resume from interruption)"""
        file_hash = self.ebook_handler.get_file_hash(input_path)[:8]
        # Save progress file in the same directory as output file
        output_dir = os.path.dirname(output_path) or '.'
        progress_file = os.path.join(output_dir, f'epub_trans_progress_{file_hash}.json')
        progress_mgr = ProgressManager(progress_file)
        
        book = self.ebook_handler.read_epub(input_path)
        
        total_tokens = 0
        chapter_count = 0
        
        items, doc_items = self.ebook_handler.get_document_items(book)
        
        print(f'EPUB contains {len(items)} items')
        
        # Collect sample text for language detection
        sample_text = ""
        for item in doc_items[:3]:  # Sample first 3 chapters
            content = item.get_content().decode('utf-8', errors='ignore')
            text = self.ebook_handler.extract_text_from_html(content)
            sample_text += text[:1000]
            if len(sample_text) > 3000:
                break
        
        src_lang = self.llm_translator.check_language(sample_text)
        print(f'Detected source language: {src_lang}')
        
        # Calculate total tokens
        for item in doc_items:
            chapter_count += 1
            content = item.get_content().decode('utf-8', errors='ignore')
            text = self.ebook_handler.extract_text_from_html(content)
            
            _, count = self.llm_translator.parse_into_blocks(text, block_size=block_size, debug=False)
            total_tokens += count
            
            if debug:
                print(f'Chapter {chapter_count}: {count} tokens')
        
        # Calculate cost (based on GPT-4o-mini pricing)
        # GPT-4o-mini: input $0.15/M tokens, output $0.6/M tokens
        # Note: If using a different model, actual costs may vary
        total_cost = total_tokens * (0.15 + 0.6) / 1000000
        
        print(f'\nStatistics:')
        print(f'Chapters: {chapter_count}')
        print(f'Total tokens: {total_tokens}')
        print(f'Estimated cost (based on GPT-4o-mini pricing): ${round(total_cost, 3)}')
        
        if test:
            print('\nTest mode only, not executing translation')
            return {
                'chapters': chapter_count,
                'tokens': total_tokens,
                'cost': total_cost
            }
        
        # Load progress if resume is enabled
        progress = None
        start_idx = 0
        translated_items = []
        
        if resume:
            progress = progress_mgr.load_progress()
            if progress:
                start_idx = progress_mgr.get_start_index(progress)
                print(f'Continue translation from chapter {start_idx + 1}')
        
        # Create new book
        new_book = self.ebook_handler.create_new_book(book, target_lang='zh')
        
        # Restore previously translated items
        if progress:
            items_data = progress.get('items', [])
            translated_items = self.ebook_handler.data_to_items(items_data, lang='zh')
            for item in translated_items:
                self.ebook_handler.add_item_to_book(new_book, item)
        
        spine_items = ['nav']
        doc_idx = 0
        
        try:
            for idx, item in enumerate(items):
                if self.ebook_handler.is_document_item(item):
                    doc_idx += 1
                    
                    # Skip already translated chapters
                    if doc_idx <= start_idx:
                        if doc_idx <= len(translated_items):
                            spine_items.append(translated_items[doc_idx - 1])
                        continue
                    
                    print(f'\nTranslating chapter {doc_idx}/{chapter_count}...')
                    
                    content = item.get_content().decode('utf-8', errors='ignore')
                    
                    # Set translation parameters on llm_translator
                    self.llm_translator.src_lang = src_lang
                    self.llm_translator.dst_lang = dst_lang
                    self.llm_translator.block_size = block_size
                    self.llm_translator.debug = debug
                    
                    # Translate HTML content
                    translated_content = self.ebook_handler.translate_html_content(
                        content, self.llm_translator
                    )
                    
                    # Create new item
                    new_item = self.ebook_handler.create_html_item(
                        title=item.title or f'Chapter {doc_idx}',
                        file_name=item.file_name,
                        content=translated_content,
                        lang='zh'
                    )
                    
                    self.ebook_handler.add_item_to_book(new_book, new_item)
                    translated_items.append(new_item)
                    spine_items.append(new_item)
                    
                    # Save progress (convert items to format-agnostic data)
                    items_data = self.ebook_handler.items_to_data(translated_items)
                    progress_mgr.save_progress(items_data, doc_idx)
                    
                elif self.ebook_handler.is_style_item(item):
                    self.ebook_handler.add_item_to_book(new_book, item)
                elif self.ebook_handler.is_image_item(item):
                    self.ebook_handler.add_item_to_book(new_book, item)
                else:
                    try:
                        self.ebook_handler.add_item_to_book(new_book, item)
                    except:
                        pass
        
        except KeyboardInterrupt:
            print('\n\nTranslation interrupted!')
            print(f'Progress saved to: {progress_file}')
            print(f'Completed {doc_idx}/{chapter_count} chapters')
            print(f'Next run will continue from chapter {doc_idx + 1}')
            return {
                'chapters': chapter_count,
                'tokens': total_tokens,
                'cost': total_cost,
                'completed': doc_idx
            }
        except Exception as e:
            print(f'\nTranslation error: {e}')
            traceback.print_exc()
            print(f'Progress saved to: {progress_file}')
            print(f'Completed {doc_idx}/{chapter_count} chapters')
            return {
                'chapters': chapter_count,
                'tokens': total_tokens,
                'cost': total_cost,
                'completed': doc_idx,
                'error': str(e)
            }
        
        # Write final EPUB file
        self.ebook_handler.write_epub(output_path, new_book, translated_items)
        
        # Clean up progress file
        progress_mgr.cleanup()
        
        print(f'\nTranslation completed! Saved to: {output_path}')
        
        return {
            'chapters': chapter_count,
            'tokens': total_tokens,
            'cost': total_cost,
            'completed': doc_idx
        }
