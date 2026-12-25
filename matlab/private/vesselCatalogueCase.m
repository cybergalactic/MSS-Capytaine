function [case_dir, vessel_name] = vesselCatalogueCase(case_name)
% Resolve a case folder, a unique JSON body_name, or a former format-suffixed name.
case_name = strrep(char(case_name), '\', '/');
if isempty(regexp(case_name, '^[A-Za-z0-9_-]+$', 'once'))
    error('MSSCapytaine:InvalidCase', 'Use a vessel name or catalogue folder.');
end
% This helper lives in matlab/private, two folders below the repository root.
root = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'vessels');
case_dir = fullfile(root, case_name);
if exist(fullfile(case_dir, 'config.json'), 'file') == 2
    config = jsondecode(fileread(fullfile(case_dir, 'config.json')));
else
    entries = dir(fullfile(root, '*', 'config.json'));
    matches = {};
    for i = 1:numel(entries)
        candidate = jsondecode(fileread(fullfile(entries(i).folder, 'config.json')));
        if isfield(candidate, 'body_name') && strcmp(char(candidate.body_name), case_name)
            matches{end+1} = entries(i).folder;
        end
    end
    if isempty(matches)
        legacy = regexp(case_name, '^(.+)_(csv|gdf|mgf|stl)$', 'tokens', 'once');
        if ~isempty(legacy)
            legacy_dir = fullfile(root, legacy{1});
            legacy_config = fullfile(legacy_dir, 'config.json');
            if isfile(legacy_config)
                candidate = jsondecode(fileread(legacy_config));
                if isfield(candidate, 'geometry_file')
                    [~, ~, extension] = fileparts(char(candidate.geometry_file));
                    if strcmpi(extension, ['.' legacy{2}])
                        matches = {legacy_dir};
                    end
                end
            end
        end
    end
    if isempty(matches)
        error('MSSCapytaine:UnknownCase', 'Unknown catalogue case: %s', case_name);
    elseif numel(matches) ~= 1
        error('MSSCapytaine:UnknownOrAmbiguousCase', ...
            'Use a catalogue folder to select a unique case: %s', case_name);
    end
    case_dir = matches{1};
    config = jsondecode(fileread(fullfile(case_dir, 'config.json')));
end
vessel_name = char(config.body_name);
end
