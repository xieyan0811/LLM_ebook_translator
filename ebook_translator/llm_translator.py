"""
LLM Translation Module
"""
import traceback
import json
import tiktoken
import iso639
from langdetect import detect
from openai import OpenAI


class LLMTranslator:
    """Handle LLM-based translation"""
    
    def __init__(self, api_key, api_base='https://api.openai.com/v1', model_name='gpt-4o-mini'):
        self.client = OpenAI(api_key=api_key, base_url=api_base)
        self.model_name = model_name
        
        # Translation settings (can be set before calling translate_html_content)
        self.src_lang = None
        self.dst_lang = 'Chinese'
        self.block_size = 4096
        self.debug = False
        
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
            
            string = f'Translate the following from {language} to fluent {dst_lang}:\n\n{text}'
            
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
            
            if ret is None:
                ret = ""
            print(f'{idx} req tokens: {token_count}, ret size: {len(ret)}')
            return ret
            
        except Exception as e:
            print('error', e)
            traceback.print_exc()
        
        return ""
    
    def translate_blocks(self, text, debug=False):
        """
        Split text into blocks and translate each block
        
        Returns:
            Translated text (blocks joined together)
        """
        blocks, total_count = self.parse_into_blocks(text, block_size=self.block_size, debug=debug)
        
        translated_parts = []
        for idx, (block, size) in enumerate(blocks):
            translated = self.translate_text(block, self.src_lang, 
                                             self.dst_lang, idx=idx, debug=debug)
            if translated:
                translated_parts.append(translated)
        
        return '\n'.join(translated_parts)
    
    def translate_json_elements(self, elements, idx="", debug=False):
        """
        Translate a list of JSON elements (dicts with 'text' key) using batch processing
        
        Automatically splits large batches if JSON size exceeds block_size to optimize API calls.
        
        Args:
            elements: List of dicts with 'text' key (and optionally other metadata like 'index')
            idx: Index for logging
            debug: Enable debug output
        
        Returns:
            Tuple of (success, result) where:
            - success: bool indicating if JSON parsing succeeded
            - result: list of translated dicts if success, or empty list if failed
        """
        if not elements:
            return True, []
        
        # Check if we need to split the batch based on block_size
        json_input = json.dumps(elements, ensure_ascii=False, indent=2)
        token_count = self.count_tokens(json_input)
        
        if token_count > self.block_size:
            if debug:
                print(f'JSON too large ({token_count} tokens > {self.block_size}), splitting into batches')
            
            # Calculate how many batches we need
            # Estimate: average tokens per element
            avg_tokens_per_element = max(1, token_count // len(elements))
            batch_size = max(1, self.block_size // avg_tokens_per_element)
            
            all_translated = []
            for batch_idx in range(0, len(elements), batch_size):
                batch_elements = elements[batch_idx:batch_idx + batch_size]
                batch_label = f'{idx}_batch{batch_idx // batch_size + 1}'
                
                success, translated_batch = self._translate_json_batch(
                    batch_elements, batch_label, debug
                )
                
                if not success:
                    print(f'Batch translation failed at {batch_label}, falling back to single translation attempt')
                    return False, []
                
                all_translated.extend(translated_batch)
            
            return True, all_translated
        else:
            # Single batch translation
            return self._translate_json_batch(elements, idx, debug)
    
    def _translate_json_batch(self, elements, idx="", debug=False):
        """
        Translate a single batch of JSON elements (internal method)
        
        Args:
            elements: List of dicts with 'text' key
            idx: Index for logging
            debug: Enable debug output
        
        Returns:
            Tuple of (success, translated_elements_list)
        """
        sys_info = "You are a skilled translator. Translate the text in each JSON object from the source language to the target language. Return a JSON array with the same structure, with translated 'text' fields. Preserve all other fields unchanged."
        
        # Create JSON input with elements
        json_input = json.dumps(elements, ensure_ascii=False, indent=2)
        token_count = self.count_tokens(json_input)
        
        try:
            language = iso639.to_name(self.src_lang)
            
            prompt = f"""Translate the following JSON array from {language} to {self.dst_lang}. 
Keep the JSON structure exactly the same, only translate the 'text' field in each object.
Return ONLY the JSON array, no other text.

{json_input}"""
            
            if debug:
                print('=========================')
                print(f'Translating {len(elements)} elements via JSON')
                print(f'Input tokens: {token_count}')
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": sys_info},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content
            
            if debug:
                print(f'Raw response (first 200 chars): {result_text[:200]}')
            
            # Try to parse JSON from response
            # Sometimes the model might include markdown code blocks
            json_str = result_text.strip()
            if json_str.startswith('```'):
                # Remove markdown code block if present
                json_str = json_str.split('```')[1]
                if json_str.startswith('json'):
                    json_str = json_str[4:]
                json_str = json_str.strip()
            
            translated_elements = json.loads(json_str)
            
            # Validate that we got back the same number of elements
            if not isinstance(translated_elements, list):
                if debug:
                    print(f'Warning: Expected list but got {type(translated_elements)}')
                return False, []
            
            if len(translated_elements) != len(elements):
                if debug:
                    print(f'Warning: Element count mismatch. Sent {len(elements)}, got {len(translated_elements)}')
                return False, []
            
            if debug:
                print(f'Successfully parsed JSON with {len(translated_elements)} elements')
                print('=========================')
            
            print(f'{idx} JSON translation: req tokens {token_count}, ret size {len(result_text)}, elements {len(translated_elements)}')
            return True, translated_elements
            
        except json.JSONDecodeError as e:
            print(f'JSON parsing error: {e}')
            if debug:
                print(f'Failed to parse response: {result_text[:200]}')
            return False, []
        except Exception as e:
            print(f'Error in JSON translation: {e}')
            traceback.print_exc()
            return False, []
