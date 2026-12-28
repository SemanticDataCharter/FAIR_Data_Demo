
"""
Data Entry Form (Step 2) for cms_prescription_drug_event wizard.

This is the main data entry step that handles the Cluster tree structure.
The form is dynamically generated based on the DM's component tree.

Each data type (XdString, XdBoolean, XdCount, etc.) has specific fields
and validation rules. Labels and constraints are read-only (from schema).
"""
from django import forms
from datetime import datetime, date, time
from decimal import Decimal

from ..utils.wizard_config import FIELD_METADATA, COMPONENT_TREE


class DataEntryForm(forms.Form):
    """
    Step 2: Data Entry Form.

    Dynamically builds form fields from the DM's component tree.
    Each field corresponds to a data component (XdString, XdQuantity, etc.)
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._build_fields_from_tree()

    def _build_fields_from_tree(self):
        """
        Build form fields from the component tree.

        FIELD_METADATA contains information about each field:
        {
            'ct_id': {
                'label': str,
                'field_type': str,  # XdString, XdBoolean, etc.
                'required': bool,
                'constraints': {...},
                'help_text': str,
            }
        }
        """
        for ct_id, meta in FIELD_METADATA.items():
            # Support both 'type' and 'field_type' keys for backward compatibility
            field_type = meta.get('type') or meta.get('field_type', 'XdString')
            label = meta.get('label', ct_id)
            required = meta.get('required', False)
            help_text = meta.get('help_text', '')
            constraints = meta.get('constraints', {})

            # Create appropriate field based on type
            field = self._create_field_for_type(
                field_type=field_type,
                label=label,
                required=required,
                help_text=help_text,
                constraints=constraints,
                ct_id=ct_id,
            )

            if field:
                self.fields[ct_id] = field

    def _create_field_for_type(self, field_type, label, required, help_text, constraints, ct_id):
        """
        Create a Django form field for a given SDC4 type.

        Args:
            field_type: SDC4 type name (XdString, XdBoolean, etc.)
            label: Display label for the field
            required: Whether field is required
            help_text: Help text to display
            constraints: Type-specific constraints
            ct_id: Component type ID for the field name

        Returns:
            Django form field instance
        """
        common_attrs = {
            'label': label,
            'required': required,
            'help_text': help_text,
        }

        widget_class = 'form-control'

        if field_type == 'XdString':
            max_length = constraints.get('max_length', 500)
            min_length = constraints.get('min_length', 0)
            pattern = constraints.get('pattern')
            enumerations = constraints.get('enumerations', [])

            # If enumerations exist, render as Select widget
            if enumerations:
                choice_list = [(e, e) for e in enumerations]
                field = forms.ChoiceField(
                    **common_attrs,
                    choices=[('', '-- Select --')] + choice_list,
                    widget=forms.Select(attrs={
                        'class': 'form-select',
                        'data-ct-id': ct_id,
                    })
                )
            else:
                # Build widget attrs - only include pattern if it's a real value
                widget_attrs = {
                    'class': widget_class,
                    'data-ct-id': ct_id,
                }
                if pattern:
                    widget_attrs['pattern'] = pattern

                field = forms.CharField(
                    **common_attrs,
                    max_length=max_length,
                    min_length=min_length,
                    widget=forms.TextInput(attrs=widget_attrs)
                )

        elif field_type == 'XdBoolean':
            # The model's own words for true and false. A list and not a checkbox: a box left unchecked would
            # not say whether the answer is no or was not given.
            words = constraints.get('trues', ['true']) + constraints.get('falses', ['false'])
            field = forms.ChoiceField(
                **common_attrs,
                choices=[('', '-- Select --')] + [(w, w) for w in words],
                widget=forms.Select(attrs={
                    'class': 'form-select',
                    'data-ct-id': ct_id,
                })
            )

        elif field_type == 'XdCount':
            min_val = constraints.get('min_inclusive')
            max_val = constraints.get('max_inclusive')

            field = forms.IntegerField(
                **common_attrs,
                min_value=min_val,
                max_value=max_val,
                widget=forms.NumberInput(attrs={
                    'class': widget_class,
                    'data-ct-id': ct_id,
                })
            )

        elif field_type == 'XdQuantity':
            min_val = constraints.get('min_inclusive')
            max_val = constraints.get('max_inclusive')
            decimal_places = constraints.get('decimal_places', 4)

            field = forms.DecimalField(
                **common_attrs,
                min_value=Decimal(str(min_val)) if min_val is not None else None,
                max_value=Decimal(str(max_val)) if max_val is not None else None,
                decimal_places=decimal_places,
                widget=forms.NumberInput(attrs={
                    'class': widget_class,
                    'step': 'any',
                    'data-ct-id': ct_id,
                })
            )

        elif field_type == 'XdFloat':
            min_val = constraints.get('min_inclusive')
            max_val = constraints.get('max_inclusive')

            field = forms.FloatField(
                **common_attrs,
                min_value=min_val,
                max_value=max_val,
                widget=forms.NumberInput(attrs={
                    'class': widget_class,
                    'step': 'any',
                    'data-ct-id': ct_id,
                })
            )

        elif field_type == 'XdDouble':
            min_val = constraints.get('min_inclusive')
            max_val = constraints.get('max_inclusive')

            field = forms.FloatField(
                **common_attrs,
                min_value=min_val,
                max_value=max_val,
                widget=forms.NumberInput(attrs={
                    'class': widget_class,
                    'step': 'any',
                    'data-ct-id': ct_id,
                })
            )

        elif field_type == 'XdToken':
            enumerations = constraints.get('enumerations', [])
            if enumerations:
                choice_list = [(e, e) for e in enumerations]
                field = forms.ChoiceField(
                    **common_attrs,
                    choices=[('', '-- Select --')] + choice_list,
                    widget=forms.Select(attrs={
                        'class': 'form-select',
                        'data-ct-id': ct_id,
                    })
                )
            else:
                field = forms.CharField(
                    **common_attrs,
                    widget=forms.TextInput(attrs={
                        'class': widget_class,
                        'data-ct-id': ct_id,
                    })
                )

        elif field_type == 'XdTemporal':
            # Determine temporal subtype from constraints
            temporal_type = constraints.get('temporal_type', 'date')

            if temporal_type == 'date':
                field = forms.DateField(
                    **common_attrs,
                    widget=forms.DateInput(attrs={
                        'class': widget_class,
                        'type': 'date',
                        'data-ct-id': ct_id,
                    })
                )
            elif temporal_type == 'time':
                field = forms.TimeField(
                    **common_attrs,
                    widget=forms.TimeInput(attrs={
                        'class': widget_class,
                        'type': 'time',
                        'data-ct-id': ct_id,
                    })
                )
            elif temporal_type == 'datetime':
                field = forms.DateTimeField(
                    **common_attrs,
                    widget=forms.DateTimeInput(attrs={
                        'class': widget_class,
                        'type': 'datetime-local',
                        'data-ct-id': ct_id,
                    })
                )
            else:
                # A duration, or part of a date
                example = {'duration': 'P1DT2H', 'year': '2026', 'year_month': '2026-12', 'month': '--12',
                           'month_day': '--12-24', 'day': '---24'}.get(temporal_type, '')
                field = forms.CharField(
                    **common_attrs,
                    widget=forms.TextInput(attrs={
                        'class': widget_class,
                        'placeholder': example,
                        'data-ct-id': ct_id,
                    })
                )

        elif field_type == 'XdOrdinal':
            # Ordinal has predefined choices
            choices = constraints.get('choices', [])
            choice_list = [(c, c) for c in choices]

            field = forms.ChoiceField(
                **common_attrs,
                choices=[('', '-- Select --')] + choice_list,
                widget=forms.Select(attrs={
                    'class': 'form-select',
                    'data-ct-id': ct_id,
                })
            )

        elif field_type == 'XdLink':
            # The model fixes the link: it is shown, not asked for
            field = forms.CharField(
                **common_attrs,
                initial=constraints.get('link', ''),
                disabled=True,
                widget=forms.TextInput(attrs={
                    'class': widget_class,
                    'data-ct-id': ct_id,
                })
            )

        else:
            # Files, intervals and lists: this form has no way to enter one, and the page says so
            return None

        return field

    def clean(self):
        """
        Validate all fields and apply cross-field validation.
        """
        cleaned_data = super().clean()

        # Convert values to appropriate types for XML generation
        for ct_id, value in list(cleaned_data.items()):
            meta = FIELD_METADATA.get(ct_id, {})
            field_type = meta.get('type') or meta.get('field_type', 'XdString')

            # Convert datetime objects to ISO strings
            if isinstance(value, datetime):
                cleaned_data[ct_id] = value.isoformat()
            elif isinstance(value, date):
                cleaned_data[ct_id] = value.isoformat()
            elif isinstance(value, time):
                cleaned_data[ct_id] = value.isoformat()
            elif isinstance(value, Decimal):
                cleaned_data[ct_id] = str(value)

        self._check_components(cleaned_data)
        return cleaned_data

    def _check_components(self, cleaned_data):
        """
        Check what the page posts beside each value: units, Exceptional Value, times and place.
        """
        for ct_id, meta in FIELD_METADATA.items():
            if ct_id not in self.fields or ct_id in self.errors:
                continue
            field_type = meta.get('type')
            entered = {name: self.data.get(f'{ct_id}_{name}') for name in
                       ('ev', 'units', 'vtb', 'vte', 'latitude', 'longitude')}
            keys = [ct_id] + [f'{ct_id}_{name}' for name in entered]
            if any(len(set(self.data.getlist(key))) > 1 for key in keys if hasattr(self.data, 'getlist')):
                self.add_error(ct_id, 'This component is in the model in more than one place, and this form cannot '
                                      'record a different value for each. Use bulk import for this record.')
                continue
            if field_type == 'XdLink':
                continue
            has_value = cleaned_data.get(ct_id) not in (None, '')
            if not has_value and entered['ev'] and field_type in ('XdBoolean', 'XdOrdinal'):
                self.add_error(ct_id, 'The model requires a value here, also beside an Exceptional Value.')
            elif not has_value and not entered['ev']:
                # Units alone are not an entry: where the model has one unit, the page always sends it
                if any(v for name, v in entered.items() if name != 'units'):
                    self.add_error(ct_id, 'Enter a value, or choose an Exceptional Value.')
            elif meta.get('units') and not entered['units'] and len(meta['units'].get('symbols') or []) != 1:
                self.add_error(ct_id, 'Choose the units.')

