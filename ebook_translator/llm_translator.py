"""
LLM Translation Module
"""
import traceback
import tiktoken
import iso639
from langdetect import detect
from openai import OpenAI


class LLMTranslator:
    """Handle LLM-based translation"""
    
    def __init__(self, api_key, api_base='https://api.openai.com/v1', model_name='gpt-4o-mini'):
        self.client = OpenAI(api_key=api_key, base_url=api_base)
        self.model_name = model_name
        
        print(f"Using model: {model_name}")
        print(f"API endpoint: {api_base}")
    
    def check_language(self, text):
        """Detect text language"""
        try:
            lang = detect(text)
            return lang
        except:
            return 'en'
    
    def count_tokens(self, text):
        """Count tokens in text"""
        enc = tiktoken.encoding_for_model(self.model_name)
        return len(enc.encode(text))
    
    def parse_into_blocks(self, data, block_size=4096, debug=False):
        """
        Split text into blocks with token count less than 
        
        Returns:
            List of tuples: [(block_text, token_count), ...]
        """
        if debug:
            print('Character count', len(data))
        
        enc = tiktoken.encoding_for_model(self.model_name)
        count = len(enc.encode(data))
        
        if debug:
            print('Token count', count)
        
        lines = data.split('\n')
        
        if debug:
            print('Paragraph count', len(lines))

        blocks = []
        arr = []
        total = 0
        
        for line in lines:
            c = len(enc.encode(line))
            if c == 0:
                continue
            if total + c > block_size:
                blocks.append(('\n'.join(arr), total))
                arr = []
                total = 0
            arr.append(line)
            total += c
        
        if len(arr) > 0:
            blocks.append(('\n'.join(arr), total))
        
        if debug:
            print('Block count', len(blocks), 'Block size', block_size)
        
        return blocks, count
    
    def translate_text(self, text, src_lang, dst_lang='Chinese', idx="", debug=False):
        """
        Translate text using LLM
        
        Args:
            text: Text to translate
            src_lang: Source language code (e.g., 'en', 'ja')
            dst_lang: Destination language name (e.g., 'Chinese', 'English')
            idx: Index for logging
            debug: Enable debug output
        
        Returns:
            Translated text
        """
        sys_info = "You are a skilled translator with a simple and clear translation style. No excessive embellishment is needed, but the translated content must be accurate."
        
        token_count = self.count_tokens(text)
        
        try:
            if debug:
                print('=========================')
                print('lang', src_lang, dst_lang)
            
            language = iso639.to_name(src_lang)
            string = f'The following is part of a document. Please translate its content from {language} to fluent {dst_lang} without modifying the HTML format:\n{text}'
            
            if debug:
                print(string[:50].replace("\n", "\t"))
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": sys_info},
                    {"role": "user", "content": string}
                ],
                temperature=0.3
            )
            
            ret = response.choices[0].message.content
            
            if debug:
                print('=========================')
            
            # Check translation result language
            try:
                ret_lang = detect(ret)
                if ret_lang == src_lang:
                    print(f'Warning: Translation result language {ret_lang} is the same as source language, translation may have failed')
            except:
                pass
            
            if debug:
                print('ret', ret[:50].replace("\n", "\t"))
                print('=========================')
            
            print(f'{idx} req tokens: {token_count}, ret size: {len(ret)}')
            return ret
            
        except Exception as e:
            print('error', e)
            traceback.print_exc()
        
        return ""
    
    def translate_blocks(self, text, src_lang, dst_lang='Chinese', block_size=4096, debug=False):
        """
        Split text into blocks and translate each block
        
        Returns:
            Translated text (blocks joined together)
        """
        blocks, total_count = self.parse_into_blocks(text, block_size=block_size, debug=debug)
        
        translated_parts = []
        for idx, (block, size) in enumerate(blocks):
            translated = self.translate_text(block, src_lang, dst_lang, idx=idx, debug=debug)
            if translated:
                translated_parts.append(translated)
        
        return '\n'.join(translated_parts)
