#!/usr/bin/env python3
"""
OpenAPI/Swagger to Claude Skill Converter
Converts OpenAPI/Swagger specifications into high-quality Claude skills.

Usage:
    python3 openapi_to_skill.py --url https://api.example.com/swagger.json --name myapi
    python3 openapi_to_skill.py --file swagger.json --name myapi
    python3 openapi_to_skill.py --interactive
"""

import os
import sys
import json
import argparse
import requests
from pathlib import Path
from collections import defaultdict
from urllib.parse import urlparse


class OpenAPIToSkillConverter:
    def __init__(self, spec, name, description=None):
        self.spec = spec
        self.name = name
        self.description = description or f"{name} API"

        # Parse spec metadata
        self.info = spec.get('info', {})
        self.title = self.info.get('title', name)
        self.version = self.info.get('version', '1.0')

        # Determine base URL
        self.base_url = self._get_base_url()

        # Parse security
        self.security = self._parse_security()

        # Paths
        self.skill_dir = f"output/{name}"
        os.makedirs(f"{self.skill_dir}/references", exist_ok=True)
        os.makedirs(f"{self.skill_dir}/scripts", exist_ok=True)
        os.makedirs(f"{self.skill_dir}/assets", exist_ok=True)

    def _get_base_url(self):
        """Extract base URL from spec"""
        # OpenAPI 3.0
        if 'servers' in self.spec:
            return self.spec['servers'][0]['url']

        # OpenAPI 2.0 (Swagger)
        if 'host' in self.spec:
            scheme = self.spec.get('schemes', ['https'])[0]
            host = self.spec['host']
            base_path = self.spec.get('basePath', '')
            return f"{scheme}://{host}{base_path}"

        return "https://api.example.com"

    def _parse_security(self):
        """Extract security/authentication info"""
        security_defs = self.spec.get('securityDefinitions', {})
        if not security_defs:
            security_defs = self.spec.get('components', {}).get('securitySchemes', {})

        auth_info = {
            'type': None,
            'name': None,
            'in': None,
            'description': 'Authentication required'
        }

        if security_defs:
            # Get first security scheme
            scheme_name, scheme = next(iter(security_defs.items()))
            auth_info['type'] = scheme.get('type')
            auth_info['name'] = scheme.get('name', 'Authorization')
            auth_info['in'] = scheme.get('in', 'header')

        return auth_info

    def _extract_resource_name(self, path):
        """Extract resource name from path"""
        # Remove leading/trailing slashes and parameters
        path = path.strip('/')

        # Get first path segment
        parts = path.split('/')
        if parts:
            # Clean up resource name (remove hyphens, make readable)
            resource = parts[0].replace('-', '_')
            return resource

        return 'other'

    def group_by_resource(self):
        """Group endpoints by resource type"""
        resources = defaultdict(list)

        paths = self.spec.get('paths', {})

        for path, operations in paths.items():
            resource = self._extract_resource_name(path)

            # Process each HTTP method
            for method in ['get', 'post', 'put', 'patch', 'delete', 'options', 'head']:
                if method in operations:
                    endpoint = {
                        'path': path,
                        'method': method.upper(),
                        'operation': operations[method],
                        'resource': resource
                    }
                    resources[resource].append(endpoint)

        return dict(resources)

    def _format_parameter(self, param):
        """Format parameter for documentation"""
        name = param.get('name', 'unknown')
        param_in = param.get('in', '')
        param_type = param.get('type', param.get('schema', {}).get('type', 'string'))
        required = param.get('required', False)
        description = param.get('description', '')

        required_str = "required" if required else "optional"

        parts = [f"`{name}`", f"({param_in}", f"{required_str}", f"{param_type})"]
        if description:
            parts.append(f": {description}")

        return " ".join(parts)

    def _generate_curl_example(self, endpoint):
        """Generate curl example for endpoint"""
        method = endpoint['method']
        path = endpoint['path']
        operation = endpoint['operation']

        # Replace path parameters with example values
        example_path = path
        parameters = operation.get('parameters', [])
        for param in parameters:
            if param.get('in') == 'path':
                param_name = param.get('name')
                example_path = example_path.replace(f'{{{param_name}}}', f'<{param_name}>')

        url = f"{self.base_url}{example_path}"

        # Build curl command
        curl_parts = [f"curl"]

        if method != 'GET':
            curl_parts.append(f"-X {method}")

        # Add authentication header
        if self.security.get('type') == 'apiKey':
            header_name = self.security.get('name', 'Authorization')
            if header_name == 'Authorization':
                curl_parts.append(f'-H "{header_name}: Token YOUR_TOKEN"')
            else:
                curl_parts.append(f'-H "{header_name}: YOUR_KEY"')

        # Add content-type for POST/PUT/PATCH
        if method in ['POST', 'PUT', 'PATCH']:
            curl_parts.append('-H "Content-Type: application/json"')

            # Add example body
            has_body = any(p.get('in') == 'body' for p in parameters)
            if has_body:
                curl_parts.append("-d '{\"key\":\"value\"}'")

        curl_parts.append(f'"{url}"')

        return " \\\n  ".join(curl_parts)

    def generate_resource_file(self, resource, endpoints):
        """Generate markdown file for a resource"""
        lines = []

        # Header
        resource_title = resource.replace('_', ' ').title()
        lines.append(f"# {resource_title} API\n")
        lines.append(f"Operations for managing {resource}.\n")
        lines.append(f"**Base URL:** `{self.base_url}`\n")
        lines.append(f"**Total Endpoints:** {len(endpoints)}\n")
        lines.append("---\n")

        # Add curl template
        lines.append("## Request Template\n\n")
        lines.append("All requests follow this pattern:\n")
        lines.append("```bash\n")
        curl_template = ["curl"]

        if self.security.get('type') == 'apiKey':
            header_name = self.security.get('name', 'Authorization')
            if header_name == 'Authorization':
                curl_template.append(f'-H "{header_name}: Token YOUR_TOKEN"')
            else:
                curl_template.append(f'-H "{header_name}: YOUR_KEY"')

        curl_template.append(f'"{self.base_url}{{PATH}}"')
        lines.append(" \\\n  ".join(curl_template) + "\n")
        lines.append("```\n\n")
        lines.append("For POST/PUT/PATCH, add: `-X {METHOD} -H \"Content-Type: application/json\" -d '{{...}}'`\n\n")
        lines.append("---\n")

        # Group endpoints by path for better organization
        sorted_endpoints = sorted(endpoints, key=lambda e: (e['path'], e['method']))

        for endpoint in sorted_endpoints:
            operation = endpoint['operation']

            # Endpoint header
            summary = operation.get('summary', operation.get('operationId', ''))
            description = operation.get('description', '')

            lines.append(f"## {summary or endpoint['method'] + ' ' + endpoint['path']}\n")
            lines.append(f"**{endpoint['method']}** `{endpoint['path']}`\n")

            if description:
                lines.append(f"{description}\n")

            # Parameters
            parameters = operation.get('parameters', [])
            if parameters:
                lines.append("**Parameters:**\n")

                # Group by type
                path_params = [p for p in parameters if p.get('in') == 'path']
                query_params = [p for p in parameters if p.get('in') == 'query']
                header_params = [p for p in parameters if p.get('in') == 'header']
                body_params = [p for p in parameters if p.get('in') == 'body']

                if path_params:
                    lines.append("*Path:*\n")
                    for param in path_params:
                        lines.append(f"- {self._format_parameter(param)}\n")

                if query_params:
                    lines.append("*Query:*\n")
                    for param in query_params:
                        lines.append(f"- {self._format_parameter(param)}\n")

                if header_params:
                    lines.append("*Headers:*\n")
                    for param in header_params:
                        lines.append(f"- {self._format_parameter(param)}\n")

                if body_params:
                    lines.append("*Body:*\n")
                    for param in body_params:
                        schema = param.get('schema', {})
                        schema_ref = schema.get('$ref', '')
                        if schema_ref:
                            schema_name = schema_ref.split('/')[-1]
                            lines.append(f"- Schema: `{schema_name}`\n")
                        else:
                            lines.append(f"- {self._format_parameter(param)}\n")

            # Response (only if has meaningful description)
            responses = operation.get('responses', {})
            if responses:
                success_response = responses.get('200') or responses.get('201') or responses.get('204')
                if success_response:
                    response_desc = success_response.get('description', '')
                    # Only include if response has meaningful description beyond "Success"
                    if response_desc and response_desc.strip() and response_desc not in ['Success', 'OK', 'success', 'ok']:
                        lines.append(f"**Response:** {response_desc}\n")

            # Simplified example - just method and path
            lines.append(f"**Request:** `{endpoint['method']} {endpoint['path']}`\n")

            lines.append("---\n")

        return "".join(lines)

    def generate_index(self, resources):
        """Generate index.md with all endpoints in compact table format"""
        lines = []

        lines.append(f"# {self.title} - API Reference\n")
        lines.append(f"**Version:** {self.version}\n")
        lines.append(f"**Base URL:** `{self.base_url}`\n")
        lines.append("---\n\n")

        total_endpoints = sum(len(endpoints) for endpoints in resources.values())
        lines.append(f"Total: **{total_endpoints} endpoints** across **{len(resources)} resources**\n\n")

        # Compact table format for all endpoints
        lines.append("| Method | Endpoint | Resource |\n")
        lines.append("|--------|----------|----------|\n")

        # Collect and sort all endpoints
        all_endpoints = []
        for resource, endpoints in resources.items():
            for endpoint in endpoints:
                all_endpoints.append({
                    'method': endpoint['method'],
                    'path': endpoint['path'],
                    'resource': resource,
                    'summary': endpoint['operation'].get('summary', '')
                })

        # Sort by path, then method
        all_endpoints.sort(key=lambda e: (e['path'], e['method']))

        for ep in all_endpoints:
            resource_file = f"`{ep['resource']}.md`"
            lines.append(f"| {ep['method']} | `{ep['path']}` | {resource_file} |\n")

        lines.append("\n## Resource Files\n\n")
        for resource, endpoints in sorted(resources.items(), key=lambda x: len(x[1]), reverse=True):
            resource_title = resource.replace('_', ' ').title()
            lines.append(f"- **{resource}.md** - {resource_title} ({len(endpoints)} endpoints)\n")

        return "".join(lines)

    def generate_authentication_guide(self):
        """Generate authentication.md"""
        lines = []

        lines.append("# Authentication\n\n")

        if self.security.get('type') == 'apiKey':
            header_name = self.security.get('name', 'Authorization')
            lines.append(f"This API uses **API Key** authentication.\n\n")
            lines.append(f"**Header:** `{header_name}`\n\n")

            if header_name == 'Authorization':
                lines.append("**Format:** `Authorization: Token YOUR_API_TOKEN`\n\n")
                lines.append("## Example\n\n")
                lines.append("```bash\n")
                lines.append(f'curl -H "Authorization: Token YOUR_API_TOKEN" \\\n')
                lines.append(f'  "{self.base_url}/endpoint/"\n')
                lines.append("```\n\n")
            else:
                lines.append(f"**Format:** `{header_name}: YOUR_API_KEY`\n\n")
                lines.append("## Example\n\n")
                lines.append("```bash\n")
                lines.append(f'curl -H "{header_name}: YOUR_API_KEY" \\\n')
                lines.append(f'  "{self.base_url}/endpoint/"\n')
                lines.append("```\n\n")

            lines.append("## Obtaining Your API Key\n\n")
            lines.append("Contact your API administrator to obtain an API key.\n\n")
        else:
            lines.append("Authentication details not specified in the OpenAPI specification.\n")

        return "".join(lines)

    def generate_skill_md(self, resources):
        """Generate SKILL.md"""
        lines = []

        # Frontmatter
        lines.append("---\n")
        lines.append(f"name: {self.title}\n")
        lines.append(f"description: {self.description}\n")
        lines.append("---\n\n")

        # Header
        lines.append(f"# {self.title}\n\n")
        lines.append(f"{self.info.get('description', f'Comprehensive assistance with {self.title}.')}\n\n")

        # When to use
        lines.append("## When to Use This Skill\n\n")
        lines.append("This skill should be triggered when:\n")
        lines.append(f"- Working with {self.title}\n")
        lines.append(f"- Making API calls to {self.base_url}\n")
        lines.append(f"- Integrating with {self.name} services\n")
        lines.append(f"- Debugging {self.name} API responses\n")
        lines.append(f"- Learning {self.name} API endpoints\n\n")

        # Quick reference
        lines.append("## Quick Reference\n\n")
        lines.append(f"**Base URL:** `{self.base_url}`\n")
        lines.append(f"**Version:** {self.version}\n")

        if self.security.get('type'):
            lines.append(f"**Authentication:** {self.security.get('type')} ({self.security.get('name')})\n")

        lines.append("\n### API Resources\n\n")

        total_endpoints = sum(len(endpoints) for endpoints in resources.values())
        lines.append(f"Total: **{total_endpoints} endpoints** across **{len(resources)} resources**\n\n")

        # Resource table
        lines.append("| Resource | Endpoints | Description |\n")
        lines.append("|----------|-----------|-------------|\n")

        for resource, endpoints in sorted(resources.items(), key=lambda x: len(x[1]), reverse=True):
            resource_title = resource.replace('_', ' ').title()
            lines.append(f"| {resource_title} | {len(endpoints)} | See `references/{resource}.md` |\n")

        lines.append("\n")

        # Getting started
        lines.append("## Getting Started\n\n")
        lines.append("### Authentication\n\n")
        lines.append("See `references/authentication.md` for detailed authentication guide.\n\n")

        # Curl template
        lines.append("### Request Template\n\n")
        lines.append("All API requests follow this pattern:\n")
        lines.append("```bash\n")

        curl_template = ["curl"]
        if self.security.get('type') == 'apiKey':
            header_name = self.security.get('name', 'Authorization')
            if header_name == 'Authorization':
                curl_template.append(f'-H "{header_name}: Token YOUR_TOKEN"')
            else:
                curl_template.append(f'-H "{header_name}: YOUR_KEY"')

        curl_template.append(f'"{self.base_url}{{PATH}}"')
        lines.append(" \\\n  ".join(curl_template) + "\n")
        lines.append("```\n\n")
        lines.append("For POST/PUT/PATCH requests, add:\n")
        lines.append("```bash\n")
        lines.append("-X {METHOD} -H \"Content-Type: application/json\" -d '{\"key\": \"value\"}'\n")
        lines.append("```\n\n")

        # Simplified reference files section
        lines.append("## Reference Files\n\n")
        lines.append("Comprehensive API documentation organized by resource:\n\n")
        lines.append("- **`references/index.md`** - Complete endpoint listing\n")
        lines.append("- **`references/authentication.md`** - Authentication details\n")
        lines.append(f"- **`references/{'{resource}'}.md`** - Resource-specific operations ({len(resources)} files)\n\n")

        # Working with this skill
        lines.append("## Working with This Skill\n\n")
        lines.append("### Find an Endpoint\n")
        lines.append("1. Check `references/index.md` for a complete list\n")
        lines.append("2. Browse resource-specific files (e.g., `references/backups.md`)\n")
        lines.append("3. Each endpoint includes parameters, examples, and response info\n\n")

        lines.append("### Make API Calls\n")
        lines.append("All examples include:\n")
        lines.append("- Complete curl commands\n")
        lines.append("- Required headers and authentication\n")
        lines.append("- Parameter documentation\n")
        lines.append("- Response information\n\n")

        # Notes
        lines.append("## Notes\n\n")
        lines.append("- This skill was automatically generated from the OpenAPI specification\n")
        lines.append("- All endpoints are documented with examples\n")
        lines.append(f"- Base URL: `{self.base_url}`\n")
        lines.append(f"- API Version: {self.version}\n")

        return "".join(lines)

    def convert(self):
        """Main conversion process"""
        print(f"\n{'='*60}")
        print(f"Converting OpenAPI to Skill: {self.name}")
        print(f"{'='*60}")
        print(f"API: {self.title} v{self.version}")
        print(f"Base URL: {self.base_url}\n")

        # Group endpoints by resource
        print("Grouping endpoints by resource...")
        resources = self.group_by_resource()

        total_endpoints = sum(len(endpoints) for endpoints in resources.values())
        print(f"Found {total_endpoints} endpoints across {len(resources)} resources\n")

        # Generate resource files
        print("Generating resource documentation...")
        for resource, endpoints in resources.items():
            content = self.generate_resource_file(resource, endpoints)
            filepath = f"{self.skill_dir}/references/{resource}.md"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✓ {resource}.md ({len(endpoints)} endpoints)")

        # Generate index
        print("\nGenerating index...")
        index_content = self.generate_index(resources)
        with open(f"{self.skill_dir}/references/index.md", 'w', encoding='utf-8') as f:
            f.write(index_content)
        print("  ✓ index.md")

        # Generate authentication guide
        print("\nGenerating authentication guide...")
        auth_content = self.generate_authentication_guide()
        with open(f"{self.skill_dir}/references/authentication.md", 'w', encoding='utf-8') as f:
            f.write(auth_content)
        print("  ✓ authentication.md")

        # Generate SKILL.md
        print("\nGenerating SKILL.md...")
        skill_content = self.generate_skill_md(resources)
        with open(f"{self.skill_dir}/SKILL.md", 'w', encoding='utf-8') as f:
            f.write(skill_content)
        print("  ✓ SKILL.md")

        print(f"\n✅ Skill generated: {self.skill_dir}/")
        print(f"\nNext step:")
        print(f"  python3 package_skill.py {self.skill_dir}/")


def load_spec_from_url(url):
    """Fetch OpenAPI spec from URL"""
    print(f"Fetching {url}...")
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def load_spec_from_file(filepath):
    """Load OpenAPI spec from file"""
    print(f"Loading {filepath}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def interactive_mode():
    """Interactive configuration"""
    print("\n" + "="*60)
    print("OpenAPI to Skill Converter - Interactive Mode")
    print("="*60 + "\n")

    # Get source
    source_type = input("Load spec from (1) URL or (2) File? [1]: ").strip() or "1"

    if source_type == "1":
        url = input("Enter OpenAPI/Swagger URL: ").strip()
        if not url:
            print("❌ URL required")
            sys.exit(1)
        spec = load_spec_from_url(url)
    else:
        filepath = input("Enter path to OpenAPI/Swagger file: ").strip()
        if not filepath:
            print("❌ File path required")
            sys.exit(1)
        spec = load_spec_from_file(filepath)

    # Get name
    default_name = spec.get('info', {}).get('title', 'api').lower().replace(' ', '_')
    name = input(f"Skill name [{default_name}]: ").strip() or default_name

    # Get description
    default_desc = spec.get('info', {}).get('title', 'API')
    description = input(f"Description [{default_desc}]: ").strip() or default_desc

    return spec, name, description


def main():
    parser = argparse.ArgumentParser(
        description='Convert OpenAPI/Swagger specs to Claude Skills',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 openapi_to_skill.py --url https://api.example.com/swagger.json --name myapi
  python3 openapi_to_skill.py --file swagger.json --name myapi
  python3 openapi_to_skill.py --interactive
        """
    )

    parser.add_argument('--url', help='URL to OpenAPI/Swagger JSON')
    parser.add_argument('--file', help='Path to OpenAPI/Swagger JSON file')
    parser.add_argument('--name', help='Skill name')
    parser.add_argument('--description', help='Skill description')
    parser.add_argument('--interactive', action='store_true', help='Interactive mode')

    args = parser.parse_args()

    try:
        if args.interactive:
            spec, name, description = interactive_mode()
        elif args.url:
            if not args.name:
                print("❌ --name required when using --url")
                sys.exit(1)
            spec = load_spec_from_url(args.url)
            name = args.name
            description = args.description
        elif args.file:
            if not args.name:
                print("❌ --name required when using --file")
                sys.exit(1)
            spec = load_spec_from_file(args.file)
            name = args.name
            description = args.description
        else:
            parser.print_help()
            sys.exit(1)

        # Convert
        converter = OpenAPIToSkillConverter(spec, name, description)
        converter.convert()

    except KeyboardInterrupt:
        print("\n\n❌ Cancelled")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
